#!/usr/bin/env python3
"""Zero-dependency multi-axis literature harvester & diversity auditor (arXiv + OpenAlex).

Supports two subcommands:
1. `search` — Runs multiple axis/basin-tagged queries against public arXiv Atom API and
   OpenAlex Works API (no API keys required), optionally snowballs backward/forward
   citations on top hits, deduplicates by DOI / arXiv ID / normalized title, tags
   time horizons and critical/negative-result stance signals, and emits a live
   diversity report + compact markdown triage table.
2. `audit-corpus` — Offline diversity & coverage check on a harvested JSON corpus
   against `wide_scan`, `scoop_check`, or `basin_jump` quotas.
"""

import argparse
import datetime
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

USER_AGENT = "empirical-ml-research-lit-harvest/3.3.0 (https://github.com/Vijayavallabh/empirical-ml-research)"

CRITICAL_STANCE_RE = re.compile(
    r"\b("
    r"fail(s|ed|ure|ing)?|flaw(s|ed)?|pitfall(s)?|myth(s)?|illusion(s)?|"
    r"rethink(ing)?|revisit(ing|ed)?|re-?evaluat(e|ing|ion)|debunk(ing|ed)?|"
    r"critiqu(e|ing)|negative result(s)?|not enough|does not|do not|without|"
    r"bias(ed|es)?|leakage|contaminat(ion|ed)|overfit(ting)?|collapse(s|d)?|"
    r"confound(ed|ing|er)?|brittle(ness)?|fallacy|mirage|fragil(e|ity)|"
    r"mislead(ing)?|spurious|shortcut(s)?|limitation(s)?|challenge(s|d|ing)?|"
    r"are .* really|is .* really|do .* really|does .* really"
    r")\b",
    re.I,
)

CODE_OR_BENCHMARK_RE = re.compile(
    r"(github\.com|huggingface\.co|\bbenchmark\b|\bdataset\b|\bcode is available\b|\bopen-?source\b)",
    re.I,
)

ARXIV_NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "arxiv": "http://arxiv.org/schemas/atom",
}


def _norm_title(title: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (title or "").lower()).strip()


def _extract_arxiv_id(raw_id: str) -> Optional[str]:
    if not raw_id:
        return None
    m = re.search(r"(\d{4}\.\d{4,5})(?:v\d+)?", raw_id)
    return m.group(1) if m else None


def _reconstruct_openalex_abstract(inv_index: Optional[Dict[str, List[int]]]) -> str:
    if not isinstance(inv_index, dict) or not inv_index:
        return ""
    pos_map: Dict[int, str] = {}
    for word, positions in inv_index.items():
        if isinstance(positions, list):
            for p in positions:
                if isinstance(p, int):
                    pos_map[p] = word
    if not pos_map:
        return ""
    return " ".join(pos_map[i] for i in sorted(pos_map.keys()))


def _classify_time_bucket(year: Optional[int], current_year: int) -> str:
    if year is None:
        return "unknown"
    age = current_year - year
    if age <= 1:
        return "bleeding_edge"
    if age <= 3:
        return "recent_canonical"
    return "foundational"


def _detect_stance_signals(title: str, abstract: str) -> List[str]:
    text = f"{title}. {abstract}"
    hits = sorted({m.group(0).lower() for m in CRITICAL_STANCE_RE.finditer(text)})
    return hits[:6]


def _http_get(url: str, timeout: float = 20.0) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def parse_arxiv_atom(xml_bytes: bytes, axis: str, query: str) -> List[Dict[str, Any]]:
    root = ET.fromstring(xml_bytes)
    papers: List[Dict[str, Any]] = []
    for entry in root.findall("atom:entry", ARXIV_NS):
        raw_id = (entry.findtext("atom:id", default="", namespaces=ARXIV_NS) or "").strip()
        title = re.sub(r"\s+", " ", (entry.findtext("atom:title", default="", namespaces=ARXIV_NS) or "").strip())
        if not title:
            continue
        abstract = re.sub(r"\s+", " ", (entry.findtext("atom:summary", default="", namespaces=ARXIV_NS) or "").strip())
        published = (entry.findtext("atom:published", default="", namespaces=ARXIV_NS) or "").strip()
        year = int(published[:4]) if len(published) >= 4 and published[:4].isdigit() else None
        authors = [
            (a.findtext("atom:name", default="", namespaces=ARXIV_NS) or "").strip()
            for a in entry.findall("atom:author", ARXIV_NS)
        ]
        authors = [a for a in authors if a]
        cats = [c.attrib.get("term", "") for c in entry.findall("atom:category", ARXIV_NS) if c.attrib.get("term")]
        doi = (entry.findtext("arxiv:doi", default="", namespaces=ARXIV_NS) or "").strip() or None
        arxiv_id = _extract_arxiv_id(raw_id)
        papers.append({
            "title": title,
            "year": year,
            "published_date": published[:10] if len(published) >= 10 else None,
            "authors": authors[:5],
            "venue": f"arXiv ({cats[0]})" if cats else "arXiv",
            "arxiv_id": arxiv_id,
            "doi": doi.lower() if doi else None,
            "openalex_id": None,
            "url": f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else raw_id,
            "cited_by_count": None,
            "abstract": abstract,
            "sources": ["arxiv"],
            "matched_axes": [axis],
            "matched_queries": [query],
            "full_text_read": False,
        })
    return papers


def parse_openalex_works(payload: Dict[str, Any], axis: str, query: str) -> List[Dict[str, Any]]:
    papers: List[Dict[str, Any]] = []
    for work in payload.get("results", []):
        if not isinstance(work, dict):
            continue
        title = re.sub(r"\s+", " ", (work.get("display_name") or work.get("title") or "").strip())
        if not title:
            continue
        year = work.get("publication_year")
        year_int = int(year) if isinstance(year, int) else None
        doi_raw = (work.get("doi") or "").strip()
        doi = re.sub(r"^https?://doi\.org/", "", doi_raw, flags=re.I).lower() or None
        oa_id = (work.get("id") or "").strip() or None
        ids = work.get("ids") or {}
        arxiv_id = _extract_arxiv_id(str(ids.get("arxiv") or ""))
        if not arxiv_id and doi and "arxiv." in doi:
            arxiv_id = _extract_arxiv_id(doi)
        primary_loc = work.get("primary_location") or {}
        source_obj = primary_loc.get("source") or {}
        venue = (source_obj.get("display_name") or "").strip() or "OpenAlex"
        landing = (primary_loc.get("landing_page_url") or "").strip()
        url = f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else (landing or (f"https://doi.org/{doi}" if doi else oa_id))
        authors = [
            (au.get("author") or {}).get("display_name", "").strip()
            for au in (work.get("authorships") or [])[:5]
            if isinstance(au, dict)
        ]
        authors = [a for a in authors if a]
        abstract = _reconstruct_openalex_abstract(work.get("abstract_inverted_index"))
        papers.append({
            "title": title,
            "year": year_int,
            "published_date": work.get("publication_date"),
            "authors": authors,
            "venue": venue,
            "arxiv_id": arxiv_id,
            "doi": doi,
            "openalex_id": oa_id,
            "url": url,
            "cited_by_count": work.get("cited_by_count"),
            "abstract": abstract,
            "referenced_works": (work.get("referenced_works") or [])[:15],
            "cited_by_api_url": work.get("cited_by_api_url"),
            "sources": ["openalex"],
            "matched_axes": [axis],
            "matched_queries": [query],
            "full_text_read": False,
        })
    return papers


def query_arxiv(query: str, axis: str, max_results: int = 10, sort: str = "relevance") -> Tuple[List[Dict[str, Any]], Optional[str]]:
    sort_by = "submittedDate" if sort == "recent" else "relevance"
    params = urllib.parse.urlencode({
        "search_query": f"all:{query}",
        "start": 0,
        "max_results": max_results,
        "sortBy": sort_by,
        "sortOrder": "descending",
    })
    url = f"https://export.arxiv.org/api/query?{params}"
    try:
        raw = _http_get(url)
        return parse_arxiv_atom(raw, axis=axis, query=query), None
    except Exception as exc:
        return [], f"arXiv query failed ({axis}::{query}): {exc}"


def query_openalex(
    query: str,
    axis: str,
    max_results: int = 10,
    since_year: Optional[int] = None,
    sort: str = "relevance",
) -> Tuple[List[Dict[str, Any]], Optional[str]]:
    params: Dict[str, Any] = {
        "search": query,
        "per-page": min(max(max_results, 1), 50),
    }
    if since_year:
        params["filter"] = f"from_publication_date:{since_year}-01-01"
    if sort == "cited":
        params["sort"] = "cited_by_count:desc"
    elif sort == "recent":
        params["sort"] = "publication_date:desc"
    url = f"https://api.openalex.org/works?{urllib.parse.urlencode(params)}"
    try:
        raw = _http_get(url)
        return parse_openalex_works(json.loads(raw.decode("utf-8")), axis=axis, query=query), None
    except Exception as exc:
        return [], f"OpenAlex query failed ({axis}::{query}): {exc}"


def snowball_openalex(
    papers: List[Dict[str, Any]],
    top_k: int = 3,
    per_seed: int = 5,
    sleep_sec: float = 0.4,
) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Fetch backward foundational refs and forward citing papers for top OpenAlex hits."""
    snowballed: List[Dict[str, Any]] = []
    errors: List[str] = []
    candidates = [p for p in papers if p.get("openalex_id")]
    candidates.sort(key=lambda p: (p.get("cited_by_count") or 0), reverse=True)

    for seed in candidates[:top_k]:
        oa_short = str(seed["openalex_id"]).rstrip("/").split("/")[-1]
        seed_axis = seed["matched_axes"][0] if seed.get("matched_axes") else "snowball"

        # Forward citations (newer follow-ups / critiques)
        fwd_url = f"https://api.openalex.org/works?{urllib.parse.urlencode({'filter': f'cites:{oa_short}', 'sort': 'publication_date:desc', 'per-page': per_seed})}"
        try:
            raw = _http_get(fwd_url)
            snowballed.extend(parse_openalex_works(json.loads(raw.decode("utf-8")), axis=f"{seed_axis}:forward_cite", query=f"cites:{oa_short}"))
        except Exception as exc:
            errors.append(f"OpenAlex forward snowball failed ({oa_short}): {exc}")
        time.sleep(sleep_sec)

        # Backward citations (foundational classics)
        refs = [str(r).rstrip("/").split("/")[-1] for r in (seed.get("referenced_works") or [])[:per_seed]]
        if refs:
            bwd_url = f"https://api.openalex.org/works?{urllib.parse.urlencode({'filter': 'openalex:' + '|'.join(refs), 'sort': 'cited_by_count:desc', 'per-page': per_seed})}"
            try:
                raw = _http_get(bwd_url)
                snowballed.extend(parse_openalex_works(json.loads(raw.decode("utf-8")), axis=f"{seed_axis}:backward_ref", query=f"refs:{oa_short}"))
            except Exception as exc:
                errors.append(f"OpenAlex backward snowball failed ({oa_short}): {exc}")
            time.sleep(sleep_sec)

    return snowballed, errors


def merge_and_deduplicate(raw_papers: List[Dict[str, Any]], current_year: Optional[int] = None) -> List[Dict[str, Any]]:
    cur_yr = current_year or datetime.date.today().year
    by_key: Dict[str, Dict[str, Any]] = {}
    alias_to_key: Dict[str, str] = {}

    for p in raw_papers:
        keys: List[str] = []
        if p.get("arxiv_id"):
            keys.append(f"arxiv:{p['arxiv_id']}")
        if p.get("doi"):
            keys.append(f"doi:{str(p['doi']).lower()}")
        nt = _norm_title(p.get("title", ""))
        if nt:
            keys.append(f"title:{nt}")
        if not keys:
            continue

        existing_key = next((alias_to_key[k] for k in keys if k in alias_to_key), None)
        if existing_key is None:
            primary = keys[0]
            rec = {
                "title": p.get("title", "").strip(),
                "year": p.get("year"),
                "published_date": p.get("published_date"),
                "authors": list(p.get("authors") or []),
                "venue": p.get("venue") or "",
                "arxiv_id": p.get("arxiv_id"),
                "doi": p.get("doi"),
                "openalex_id": p.get("openalex_id"),
                "url": p.get("url"),
                "cited_by_count": p.get("cited_by_count"),
                "abstract": p.get("abstract") or "",
                "sources": list(dict.fromkeys(p.get("sources") or [])),
                "matched_axes": list(dict.fromkeys(p.get("matched_axes") or [])),
                "matched_queries": list(dict.fromkeys(p.get("matched_queries") or [])),
                "full_text_read": bool(p.get("full_text_read", False)),
            }
            by_key[primary] = rec
            for k in keys:
                alias_to_key[k] = primary
        else:
            rec = by_key[existing_key]
            for k in keys:
                alias_to_key[k] = existing_key
            rec["sources"] = list(dict.fromkeys(rec["sources"] + list(p.get("sources") or [])))
            rec["matched_axes"] = list(dict.fromkeys(rec["matched_axes"] + list(p.get("matched_axes") or [])))
            rec["matched_queries"] = list(dict.fromkeys(rec["matched_queries"] + list(p.get("matched_queries") or [])))
            if not rec.get("arxiv_id") and p.get("arxiv_id"):
                rec["arxiv_id"] = p["arxiv_id"]
            if not rec.get("doi") and p.get("doi"):
                rec["doi"] = p["doi"]
            if not rec.get("openalex_id") and p.get("openalex_id"):
                rec["openalex_id"] = p["openalex_id"]
            if rec.get("cited_by_count") is None and p.get("cited_by_count") is not None:
                rec["cited_by_count"] = p["cited_by_count"]
            elif rec.get("cited_by_count") is not None and p.get("cited_by_count") is not None:
                rec["cited_by_count"] = max(rec["cited_by_count"], p["cited_by_count"])
            if len(p.get("abstract") or "") > len(rec.get("abstract") or ""):
                rec["abstract"] = p["abstract"]
            if (rec.get("venue") in ("", "OpenAlex") or str(rec.get("venue", "")).startswith("arXiv")) and p.get("venue") not in ("", "OpenAlex", None) and not str(p.get("venue", "")).startswith("arXiv"):
                rec["venue"] = p["venue"]
            if rec.get("year") is None and p.get("year") is not None:
                rec["year"] = p["year"]
            rec["full_text_read"] = bool(rec.get("full_text_read") or p.get("full_text_read"))

    enriched: List[Dict[str, Any]] = []
    for rec in by_key.values():
        stance = _detect_stance_signals(rec["title"], rec["abstract"])
        rec["time_bucket"] = _classify_time_bucket(rec.get("year"), cur_yr)
        rec["stance_signals"] = stance
        rec["is_critical_or_negative"] = len(stance) > 0
        rec["has_code_or_benchmark_hint"] = bool(CODE_OR_BENCHMARK_RE.search(f"{rec['title']} {rec['abstract']}"))
        enriched.append(rec)

    # Sort: cross-axis hits first, then critical/recent + citations
    enriched.sort(
        key=lambda r: (
            len(r["matched_axes"]),
            1 if r["is_critical_or_negative"] else 0,
            r["cited_by_count"] if isinstance(r.get("cited_by_count"), int) else -1,
            r["year"] if isinstance(r.get("year"), int) else 0,
        ),
        reverse=True,
    )
    return enriched


def audit_corpus_diversity(
    papers: List[Dict[str, Any]],
    mode: str = "wide_scan",
) -> Dict[str, Any]:
    axis_counts: Counter = Counter()
    base_basin_counts: Counter = Counter()
    time_counts: Counter = Counter()
    source_counts: Counter = Counter()
    critical_count = 0
    full_text_count = 0
    code_hint_count = 0

    for p in papers:
        for ax in p.get("matched_axes") or ["unspecified"]:
            axis_counts[ax] += 1
            base_basin_counts[str(ax).split(":")[0]] += 1
        time_counts[p.get("time_bucket") or "unknown"] += 1
        for src in p.get("sources") or ["manual"]:
            source_counts[src] += 1
        if p.get("is_critical_or_negative"):
            critical_count += 1
        if p.get("full_text_read"):
            full_text_count += 1
        if p.get("has_code_or_benchmark_hint"):
            code_hint_count += 1

    warnings: List[str] = []
    total = len(papers)
    distinct_basins = len([b for b in base_basin_counts if b != "unspecified"])

    if mode == "wide_scan":
        if total < 30:
            warnings.append(f"Shallow wide scan: only {total} unique papers harvested (target 40-80 across >=3 basins before deep-reading 10-15 full texts).")
        if distinct_basins < 3:
            warnings.append(f"Low basin diversity: only {distinct_basins} distinct basin/axis label(s) covered (target >=3 orthogonal basins).")
        if critical_count < 3:
            warnings.append(f"Echo-chamber risk: only {critical_count} critical/negative/critique paper(s) detected (target >=3-5 pro+contra balance; add negative/failure/critique queries).")
        if time_counts.get("bleeding_edge", 0) < 3:
            warnings.append(f"Scoop risk: only {time_counts.get('bleeding_edge', 0)} bleeding-edge paper(s) from the last 0-1 years.")
        if time_counts.get("foundational", 0) + time_counts.get("recent_canonical", 0) < 3:
            warnings.append("Missing canonical/foundational grounding: include older accepted NeurIPS/ICLR/ICML or backward-cited classics to avoid reinventing prior work.")
    elif mode == "scoop_check":
        if total < 10:
            warnings.append(f"Thin Turn-5 scoop check: only {total} targeted papers retrieved (target 15-30 across direct + adjacent-field synonym queries).")
        if distinct_basins < 2:
            warnings.append(f"Single-terminology scoop check: only {distinct_basins} query axis covered; add >=2 adjacent-subfield synonym queries.")
    elif mode == "basin_jump":
        if total < 10:
            warnings.append(f"Thin post-result basin-jump scan: only {total} papers retrieved in the new basin/anomaly space (target 10-25).")
        if critical_count < 1:
            warnings.append("No negative/critique papers found in the new basin; verify whether this anomaly is already documented.")

    return {
        "mode": mode,
        "total_unique_papers": total,
        "distinct_basins": distinct_basins,
        "basin_counts": dict(base_basin_counts),
        "axis_counts": dict(axis_counts),
        "time_buckets": dict(time_counts),
        "source_counts": dict(source_counts),
        "critical_or_negative_papers": critical_count,
        "code_or_benchmark_hint_papers": code_hint_count,
        "full_text_read_papers": full_text_count,
        "warnings": warnings,
    }


def render_markdown_table(papers: List[Dict[str, Any]], report: Dict[str, Any], limit: int = 40) -> str:
    lines = [
        f"# Literature Harvest Summary ({report['mode']})",
        "",
        f"- **Total unique papers:** {report['total_unique_papers']} | **Distinct basins/axes:** {report['distinct_basins']}",
        f"- **Time buckets:** {report['time_buckets']}",
        f"- **Critical/negative stance papers:** {report['critical_or_negative_papers']} | **Code/benchmark hints:** {report['code_or_benchmark_hint_papers']}",
    ]
    if report["warnings"]:
        lines.append("- **Diversity warnings:**")
        for w in report["warnings"]:
            lines.append(f"  - {w}")
    lines.extend([
        "",
        "| # | Year | Cites | Basins/Axes | Stance | Venue | Title & Link |",
        "| :---: | :---: | :---: | :--- | :---: | :--- | :--- |",
    ])
    for idx, p in enumerate(papers[:limit], start=1):
        yr = p.get("year") or "?"
        cites = p["cited_by_count"] if p.get("cited_by_count") is not None else "-"
        axes = ", ".join(p.get("matched_axes") or [])
        stance = "CRIT/NEG" if p.get("is_critical_or_negative") else "std"
        venue = str(p.get("venue") or "").replace("|", "/")[:28]
        title = str(p.get("title") or "").replace("|", "/")
        url = p.get("url") or ""
        tlink = f"[{title}]({url})" if url else title
        lines.append(f"| {idx} | {yr} | {cites} | `{axes}` | {stance} | {venue} | {tlink} |")
    return "\n".join(lines) + "\n"


def _parse_query_specs(raw_queries: List[str], queries_file: Optional[str]) -> List[Tuple[str, str]]:
    specs: List[Tuple[str, str]] = []
    if queries_file:
        data = json.loads(Path(queries_file).read_text(encoding="utf-8-sig"))
        if isinstance(data, list):
            for item in data:
                if isinstance(item, dict) and item.get("query"):
                    specs.append((str(item.get("axis") or item.get("basin") or "general").strip(), str(item["query"]).strip()))
                elif isinstance(item, str) and item.strip():
                    raw_queries.append(item.strip())
        elif isinstance(data, dict):
            for k, v in data.items():
                if isinstance(v, list):
                    for q in v:
                        if str(q).strip():
                            specs.append((str(k).strip(), str(q).strip()))
                elif isinstance(v, str) and v.strip():
                    specs.append((str(k).strip(), v.strip()))

    for rq in raw_queries:
        if "::" in rq:
            ax, q = rq.split("::", 1)
            specs.append((ax.strip() or "general", q.strip()))
        else:
            specs.append(("general", rq.strip()))
    return [(a, q) for a, q in specs if q]


def main() -> int:
    parser = argparse.ArgumentParser(description="Multi-axis literature harvester & diversity auditor (arXiv + OpenAlex).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_search = sub.add_parser("search", help="Harvest papers across tagged queries from arXiv and OpenAlex.")
    p_search.add_argument("--query", action="append", default=[], help="Query as 'basin_or_axis::search terms' (repeatable).")
    p_search.add_argument("--queries-file", default=None, help="JSON file of queries ({basin: [q1, q2]} or [{axis, query}]).")
    p_search.add_argument("--sources", default="arxiv,openalex", help="Comma-separated sources: arxiv,openalex (default: both).")
    p_search.add_argument("--per-query", type=int, default=8, help="Max results per source per query (default: 8).")
    p_search.add_argument("--since-year", type=int, default=None, help="Optional lower publication year bound for OpenAlex.")
    p_search.add_argument("--sort", choices=["relevance", "cited", "recent"], default="relevance", help="Sort priority.")
    p_search.add_argument("--snowball-top", type=int, default=0, help="Snowball backward/forward citations on top-K OpenAlex hits (default: 0).")
    p_search.add_argument("--mode", choices=["wide_scan", "scoop_check", "basin_jump"], default="wide_scan", help="Diversity quota mode.")
    p_search.add_argument("--sleep", type=float, default=0.5, help="Polite delay seconds between requests (default: 0.5).")
    p_search.add_argument("--output", default=None, help="Path to write full harvested JSON.")
    p_search.add_argument("--markdown-out", default=None, help="Optional path to write compact Markdown triage table.")
    p_search.add_argument("--json", action="store_true", help="Print full JSON report to stdout.")

    p_audit = sub.add_parser("audit-corpus", help="Audit an existing harvested JSON corpus offline against diversity quotas.")
    p_audit.add_argument("--input", required=True, help="Path to harvested JSON file.")
    p_audit.add_argument("--mode", choices=["wide_scan", "scoop_check", "basin_jump"], default="wide_scan")
    p_audit.add_argument("--json", action="store_true", help="Emit audit JSON to stdout.")

    args = parser.parse_args()

    if args.cmd == "audit-corpus":
        in_path = Path(args.input)
        if not in_path.exists():
            print(f"ERROR: file not found: {in_path}", file=sys.stderr)
            return 2
        try:
            data = json.loads(in_path.read_text(encoding="utf-8-sig"))
        except json.JSONDecodeError as exc:
            print(f"ERROR: invalid JSON in {in_path}: {exc}", file=sys.stderr)
            return 2
        raw_list = data["papers"] if isinstance(data, dict) and isinstance(data.get("papers"), list) else (data if isinstance(data, list) else None)
        if raw_list is None:
            print("ERROR: expected JSON list of papers or {'papers': [...]}", file=sys.stderr)
            return 2
        merged = merge_and_deduplicate(raw_list)
        rep = audit_corpus_diversity(merged, mode=args.mode)
        if args.json:
            print(json.dumps(rep, indent=2))
        else:
            print(f"Corpus Audit ({args.mode}): {rep['total_unique_papers']} unique papers across {rep['distinct_basins']} basin(s)")
            print(f"Time buckets: {rep['time_buckets']} | Critical/negative: {rep['critical_or_negative_papers']} | Full-text read: {rep['full_text_read_papers']}")
            print(f"Warnings: {len(rep['warnings'])}")
            for w in rep["warnings"]:
                print(f"  [WARN] {w}")
        return 0

    # search subcommand
    specs = _parse_query_specs(args.query, args.queries_file)
    if not specs:
        print("ERROR: provide at least one --query or --queries-file.", file=sys.stderr)
        return 2

    sources = {s.strip().lower() for s in args.sources.split(",") if s.strip()}
    raw_papers: List[Dict[str, Any]] = []
    fetch_errors: List[str] = []

    for axis, q in specs:
        if "arxiv" in sources:
            ps, err = query_arxiv(q, axis=axis, max_results=args.per_query, sort=args.sort)
            raw_papers.extend(ps)
            if err:
                fetch_errors.append(err)
            time.sleep(args.sleep)
        if "openalex" in sources:
            ps, err = query_openalex(q, axis=axis, max_results=args.per_query, since_year=args.since_year, sort=args.sort)
            raw_papers.extend(ps)
            if err:
                fetch_errors.append(err)
            time.sleep(args.sleep)

    if args.snowball_top > 0 and "openalex" in sources:
        sb_papers, sb_errs = snowball_openalex(raw_papers, top_k=args.snowball_top, sleep_sec=args.sleep)
        raw_papers.extend(sb_papers)
        fetch_errors.extend(sb_errs)

    merged = merge_and_deduplicate(raw_papers)
    report = audit_corpus_diversity(merged, mode=args.mode)
    bundle = {
        "diversity_report": report,
        "fetch_errors": fetch_errors,
        "queries_executed": [{"axis": a, "query": q} for a, q in specs],
        "papers": merged,
    }

    if args.output:
        out_p = Path(args.output)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(bundle, indent=2) + "\n", encoding="utf-8")

    if args.markdown_out:
        md_p = Path(args.markdown_out)
        md_p.parent.mkdir(parents=True, exist_ok=True)
        md_p.write_text(render_markdown_table(merged, report), encoding="utf-8")

    if args.json:
        print(json.dumps(bundle, indent=2))
    else:
        print(f"Harvested {report['total_unique_papers']} unique papers ({args.mode}) across {report['distinct_basins']} basin(s)/axes.")
        print(f"Sources: {report['source_counts']} | Time buckets: {report['time_buckets']} | Critical/negative: {report['critical_or_negative_papers']}")
        if fetch_errors:
            print(f"Fetch errors: {len(fetch_errors)}")
            for fe in fetch_errors:
                print(f"  [FETCH-ERR] {fe}")
        if report["warnings"]:
            print(f"Diversity warnings: {len(report['warnings'])}")
            for w in report["warnings"]:
                print(f"  [WARN] {w}")
        if args.output:
            print(f"Saved JSON: {args.output}")
        if args.markdown_out:
            print(f"Saved Markdown: {args.markdown_out}")

    return 0 if merged or not fetch_errors else 1


if __name__ == "__main__":
    sys.exit(main())
