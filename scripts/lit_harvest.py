#!/usr/bin/env python3
"""Zero-dependency multi-axis literature harvester & diversity auditor (arXiv + OpenAlex).

Supports two subcommands:
1. `search` — Runs multiple axis/basin-tagged queries against public arXiv Atom API and
   OpenAlex Works API (no API keys required), honors arXiv rate limits with retries,
   optionally snowballs backward/forward citations per basin, deduplicates transitively
   by arXiv ID / DOI / normalized title, preserves recency ordering for scoop checks,
   tags time horizons and high-precision critical/negative stance signals, and emits a
   diversity report + compact markdown triage table.
2. `audit-corpus` — Offline diversity & coverage check on a harvested JSON corpus
   against `wide_scan`, `scoop_check`, or `basin_jump` quotas.
"""

import argparse
import datetime
import html
import json
import random
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

USER_AGENT = "empirical-ml-research-lit-harvest/3.4.0 (https://github.com/Vijayavallabh/empirical-ml-research)"

TITLE_CRITICAL_RE = re.compile(
    r"\b("
    r"fail(s|ed|ure|ing)?|flaw(s|ed)?|pitfall(s)?|myth(s)?|illusion(s)?|"
    r"mirage|fallacy|rethink(ing)?|revisit(ing|ed)?|re-?evaluat(e|ing|ion)|"
    r"debunk(ing|ed)?|critiqu(e|ing)|negative result(s)?|not enough|"
    r"brittle(ness)?|fragil(e|ity)|mislead(ing)?|spurious|shortcut(s)?|"
    r"leakage|contaminat(ion|ed)|confound(ed|ing|er)?|"
    r"(?:judge|eval(?:uation)?|length|position|verbosity|selection)\s+bias|"
    r"(?:are|is|do|does)\s+[^.?!;\n]{1,70}?\breally\b"
    r")\b",
    re.I,
)

ABSTRACT_CRITICAL_RE = re.compile(
    r"\b("
    r"negative result(s)?|"
    r"fails?\s+to\s+(?:beat|outperform|improve|generalize|scale)|"
    r"does\s+not\s+(?:beat|outperform|improve|generalize|scale)|"
    r"do\s+not\s+(?:beat|outperform|improve|generalize|scale)|"
    r"no\s+better\s+than|no\s+significant\s+(?:gain|improvement)|"
    r"data\s+contamination|benchmark\s+leakage|evaluation\s+flaw(s)?|"
    r"spurious\s+correlation(s)?|debunk(ing|ed)?|illusion|mirage|fallacy|"
    r"pitfall(s)?|confound(ed|ing|er)?|overestimat(ed|ing|ion)|"
    r"rethink(ing)?|re-?evaluat(e|ing|ion)|"
    r"(?:judge|eval(?:uation)?|length|position|verbosity|selection)\s+bias"
    r")\b",
    re.I,
)

CODE_OR_BENCHMARK_RE = re.compile(
    r"(github\.com|huggingface\.co|\bbenchmark\b|\bdataset\b|\bcode is available\b|\bopen-?source\b)",
    re.I,
)

ARXIV_PREFIX_RE = re.compile(r"\b(?:all|ti|au|abs|co|jr|cat|rn|id):", re.I)

ARXIV_NS = {
    "atom": "http://www.w3.org/2005/Atom",
    "arxiv": "http://arxiv.org/schemas/atom",
}

_LAST_HOST_CALL: Dict[str, float] = {}


def _safe_int(val: Any) -> Optional[int]:
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, int):
        return val
    if isinstance(val, str) and val.strip().lstrip("-").isdigit():
        try:
            return int(val.strip())
        except ValueError:
            return None
    return None


def _as_str_list(val: Any) -> List[str]:
    if val is None:
        return []
    if isinstance(val, str):
        s = val.strip()
        return [s] if s else []
    if isinstance(val, list):
        return [str(x).strip() for x in val if isinstance(x, (str, int, float)) and not isinstance(x, bool) and str(x).strip()]
    return []


def _norm_title(title: str) -> str:
    cleaned = html.unescape(title or "")
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = unicodedata.normalize("NFKD", cleaned).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", " ", cleaned.lower()).strip()


def _extract_arxiv_id(raw_id: Any) -> Optional[str]:
    if not raw_id or not isinstance(raw_id, str):
        return None
    s = raw_id.strip()
    m = re.search(r"(\d{4}\.\d{4,5})(?:v\d+)?", s)
    if m:
        return m.group(1)
    m_old = re.search(r"\b([a-z-]+(?:\.[A-Z]{2})?/\d{7})(?:v\d+)?\b", s)
    return m_old.group(1) if m_old else None


def _norm_doi(raw_doi: Any) -> Optional[str]:
    if not raw_doi or not isinstance(raw_doi, str):
        return None
    cleaned = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", raw_doi.strip(), flags=re.I)
    cleaned = re.sub(r"^doi:\s*", "", cleaned, flags=re.I).strip().lower()
    return cleaned or None


def _reconstruct_openalex_abstract(inv_index: Optional[Dict[str, List[int]]]) -> str:
    if not isinstance(inv_index, dict) or not inv_index:
        return ""
    pos_map: Dict[int, str] = {}
    for word, positions in inv_index.items():
        if isinstance(positions, list):
            for p in positions:
                if type(p) is int:
                    pos_map[p] = word
    if not pos_map:
        return ""
    return " ".join(pos_map[i] for i in sorted(pos_map.keys()))


def _classify_time_bucket(year: Optional[int], current_year: int) -> str:
    yr = _safe_int(year)
    if yr is None:
        return "unknown"
    age = current_year - yr
    if age <= 1:
        return "bleeding_edge"
    if age <= 3:
        return "recent_canonical"
    return "foundational"


def _detect_stance_signals(title: str, abstract: str) -> List[str]:
    hits: Set[str] = set()
    for m in TITLE_CRITICAL_RE.finditer(title or ""):
        hits.add(f"title:{m.group(0).lower().strip()}")
    for m in ABSTRACT_CRITICAL_RE.finditer(abstract or ""):
        hits.add(f"abs:{m.group(0).lower().strip()}")
    return sorted(hits)[:6]


def build_arxiv_search_query(
    query: str,
    since_year: Optional[int] = None,
    categories: Optional[List[str]] = None,
) -> str:
    q = (query or "").strip()
    if not q:
        return ""
    if ARXIV_PREFIX_RE.search(q):
        base = f"({q})"
    else:
        tokens = re.findall(r'"[^"]+"|[^\s]+', q)
        clauses: List[str] = []
        for tok in tokens:
            if tok.startswith('"') and tok.endswith('"') and len(tok) > 2:
                inner = re.sub(r"[:()+]+", " ", tok[1:-1]).strip()
                if inner:
                    clauses.append(f'all:"{inner}"')
            else:
                clean = re.sub(r'^[\s:+()\[\]{}"\']+|[\s:+()\[\]{}"\']+$', "", tok)
                clean = re.sub(r"[:()\[\]{}]+", "", clean)
                if not clean or clean.upper() in {"AND", "OR", "NOT"}:
                    continue
                if "-" in clean:
                    clauses.append(f'all:"{clean}"')
                else:
                    clauses.append(f"all:{clean}")
        base = " AND ".join(clauses) if clauses else f'all:"{q}"'
        if len(clauses) > 1:
            base = f"({base})"

    parts = [base]
    cats = [c.strip() for c in (categories or []) if c.strip()]
    if cats:
        cat_expr = " OR ".join(f"cat:{c}" for c in cats)
        parts.append(f"({cat_expr})")
    if since_year is not None:
        parts.append(f"submittedDate:[{int(since_year)}01010000 TO 999912312359]")
    return " AND ".join(parts)


def _http_get(url: str, timeout: float = 25.0, min_host_interval: float = 0.0, max_retries: int = 3) -> bytes:
    host = urllib.parse.urlparse(url).netloc.lower()
    effective_interval = max(min_host_interval, 3.0 if "export.arxiv.org" in host else 0.0)

    last_exc: Optional[Exception] = None
    for attempt in range(max_retries):
        now = time.monotonic()
        prev = _LAST_HOST_CALL.get(host)
        if prev is not None and effective_interval > 0:
            wait = effective_interval - (now - prev)
            if wait > 0:
                time.sleep(wait)
        _LAST_HOST_CALL[host] = time.monotonic()

        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            last_exc = exc
            if exc.code in (429, 500, 502, 503, 504) and attempt + 1 < max_retries:
                retry_after = exc.headers.get("Retry-After") if exc.headers else None
                delay = float(retry_after) if (retry_after and retry_after.isdigit()) else (2.0 ** (attempt + 1) + random.uniform(0.1, 0.5))
                time.sleep(min(delay, 30.0))
                continue
            raise
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_exc = exc
            if attempt + 1 < max_retries:
                time.sleep(2.0 ** (attempt + 1))
                continue
            raise
    assert last_exc is not None
    raise last_exc


def parse_arxiv_atom(xml_bytes: bytes, axis: str, query: str) -> List[Dict[str, Any]]:
    root = ET.fromstring(xml_bytes)
    papers: List[Dict[str, Any]] = []
    for entry in root.findall("atom:entry", ARXIV_NS):
        raw_id = (entry.findtext("atom:id", default="", namespaces=ARXIV_NS) or "").strip()
        title = re.sub(r"\s+", " ", (entry.findtext("atom:title", default="", namespaces=ARXIV_NS) or "").strip())
        abstract = re.sub(r"\s+", " ", (entry.findtext("atom:summary", default="", namespaces=ARXIV_NS) or "").strip())
        arxiv_id = _extract_arxiv_id(raw_id)

        if "arxiv.org/api/errors" in raw_id.lower() or (title.lower() == "error" and not arxiv_id):
            raise ValueError(f"arXiv API returned error entry: {abstract or raw_id}")
        if not title:
            continue

        published = (entry.findtext("atom:published", default="", namespaces=ARXIV_NS) or "").strip()
        year = _safe_int(published[:4]) if len(published) >= 4 else None
        authors = [
            (a.findtext("atom:name", default="", namespaces=ARXIV_NS) or "").strip()
            for a in entry.findall("atom:author", ARXIV_NS)
        ]
        authors = [a for a in authors if a]
        cats = [c.attrib.get("term", "") for c in entry.findall("atom:category", ARXIV_NS) if c.attrib.get("term")]
        doi = _norm_doi(entry.findtext("arxiv:doi", default="", namespaces=ARXIV_NS))
        papers.append({
            "title": title,
            "year": year,
            "published_date": published[:10] if len(published) >= 10 else None,
            "authors": authors[:5],
            "venue": f"arXiv ({cats[0]})" if cats else "arXiv",
            "arxiv_id": arxiv_id,
            "doi": doi,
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
    for work in (payload.get("results") or []):
        if not isinstance(work, dict):
            continue
        title = re.sub(r"\s+", " ", (work.get("display_name") or work.get("title") or "").strip())
        if not title:
            continue
        year_int = _safe_int(work.get("publication_year"))
        doi = _norm_doi(work.get("doi"))
        oa_id = (work.get("id") or "").strip() or None
        ids = work.get("ids") or {}
        arxiv_id = _extract_arxiv_id(ids.get("arxiv"))
        if not arxiv_id and doi and "arxiv." in doi:
            arxiv_id = _extract_arxiv_id(doi)
        primary_loc = work.get("primary_location") or {}
        source_obj = primary_loc.get("source") or {}
        venue = (source_obj.get("display_name") or "").strip() or "OpenAlex"
        landing = (primary_loc.get("landing_page_url") or "").strip()
        url = f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else (landing or (f"https://doi.org/{doi}" if doi else oa_id))
        authors = [
            ((au.get("author") or {}).get("display_name") or "").strip()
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
            "cited_by_count": _safe_int(work.get("cited_by_count")),
            "abstract": abstract,
            "sources": ["openalex"],
            "matched_axes": [axis],
            "matched_queries": [query],
            "full_text_read": False,
        })
    return papers


def query_arxiv(
    query: str,
    axis: str,
    max_results: int = 8,
    since_year: Optional[int] = None,
    sort: str = "relevance",
    categories: Optional[List[str]] = None,
) -> Tuple[List[Dict[str, Any]], Optional[str]]:
    sort_by = "submittedDate" if sort == "recent" else "relevance"
    clamped = min(max(int(max_results), 1), 100)
    search_q = build_arxiv_search_query(query, since_year=since_year, categories=categories)
    params = urllib.parse.urlencode({
        "search_query": search_q,
        "start": 0,
        "max_results": clamped,
        "sortBy": sort_by,
        "sortOrder": "descending",
    })
    url = f"https://export.arxiv.org/api/query?{params}"
    try:
        raw = _http_get(url, min_host_interval=3.0)
        return parse_arxiv_atom(raw, axis=axis, query=query), None
    except Exception as exc:
        return [], f"arXiv query failed ({axis}::{query}): {exc}"


def query_openalex(
    query: str,
    axis: str,
    max_results: int = 8,
    since_year: Optional[int] = None,
    sort: str = "relevance",
    sleep_sec: float = 0.4,
) -> Tuple[List[Dict[str, Any]], Optional[str]]:
    params: Dict[str, Any] = {
        "search": query,
        "per-page": min(max(int(max_results), 1), 50),
    }
    if since_year:
        params["filter"] = f"from_publication_date:{int(since_year)}-01-01"
    if sort == "cited":
        params["sort"] = "cited_by_count:desc"
    elif sort == "recent":
        params["sort"] = "publication_date:desc"
    url = f"https://api.openalex.org/works?{urllib.parse.urlencode(params)}"
    try:
        raw = _http_get(url, min_host_interval=sleep_sec)
        return parse_openalex_works(json.loads(raw.decode("utf-8")), axis=axis, query=query), None
    except Exception as exc:
        return [], f"OpenAlex query failed ({axis}::{query}): {exc}"


def snowball_openalex(
    papers: List[Dict[str, Any]],
    top_k: int = 3,
    per_seed: int = 5,
    sleep_sec: float = 0.4,
) -> Tuple[List[Dict[str, Any]], List[str]]:
    """Snowball backward foundational refs (sorted by citations) and forward recent cites, round-robin across basins."""
    snowballed: List[Dict[str, Any]] = []
    errors: List[str] = []
    clamped_per = min(max(int(per_seed), 1), 50)

    # Deduplicate candidate seeds by openalex_id first, then group by base basin
    deduped_by_oa: Dict[str, Dict[str, Any]] = {}
    for p in papers:
        oa = p.get("openalex_id")
        if oa and oa not in deduped_by_oa:
            deduped_by_oa[oa] = p

    by_basin: Dict[str, List[Dict[str, Any]]] = {}
    for p in deduped_by_oa.values():
        axes = _as_str_list(p.get("matched_axes"))
        basin = axes[0].split(":")[0] if axes else "general"
        by_basin.setdefault(basin, []).append(p)
    for blist in by_basin.values():
        blist.sort(key=lambda r: (_safe_int(r.get("cited_by_count")) or 0), reverse=True)

    # Round-robin selection across basins so one high-citation basin cannot monopolize snowballing
    selected: List[Tuple[str, Dict[str, Any]]] = []
    basin_keys = sorted(by_basin.keys())
    idx = 0
    while len(selected) < top_k and basin_keys:
        next_keys: List[str] = []
        for b in basin_keys:
            if len(selected) >= top_k:
                break
            if idx < len(by_basin[b]):
                selected.append((b, by_basin[b][idx]))
                if idx + 1 < len(by_basin[b]):
                    next_keys.append(b)
        basin_keys = next_keys
        idx += 1

    for seed_basin, seed in selected:
        oa_short = str(seed["openalex_id"]).rstrip("/").split("/")[-1]

        # Forward citations (newest follow-ups / critiques)
        fwd_url = f"https://api.openalex.org/works?{urllib.parse.urlencode({'filter': f'cites:{oa_short}', 'sort': 'publication_date:desc', 'per-page': clamped_per})}"
        try:
            raw = _http_get(fwd_url, min_host_interval=sleep_sec)
            snowballed.extend(
                parse_openalex_works(json.loads(raw.decode("utf-8")), axis=f"{seed_basin}:forward_cite", query=f"cites:{oa_short}")
            )
        except Exception as exc:
            errors.append(f"OpenAlex forward snowball failed ({oa_short}): {exc}")

        # Backward references (most-cited foundational classics across the entire reference list)
        bwd_url = f"https://api.openalex.org/works?{urllib.parse.urlencode({'filter': f'cited_by:{oa_short}', 'sort': 'cited_by_count:desc', 'per-page': clamped_per})}"
        try:
            raw = _http_get(bwd_url, min_host_interval=sleep_sec)
            snowballed.extend(
                parse_openalex_works(json.loads(raw.decode("utf-8")), axis=f"{seed_basin}:backward_ref", query=f"cited_by:{oa_short}")
            )
        except Exception as exc:
            errors.append(f"OpenAlex backward snowball failed ({oa_short}): {exc}")

    return snowballed, errors


def _merge_two(dst: Dict[str, Any], src: Dict[str, Any]) -> None:
    dst["sources"] = list(dict.fromkeys(dst["sources"] + src["sources"]))
    dst["matched_axes"] = list(dict.fromkeys(dst["matched_axes"] + src["matched_axes"]))
    dst["matched_queries"] = list(dict.fromkeys(dst["matched_queries"] + src["matched_queries"]))
    if not dst.get("arxiv_id") and src.get("arxiv_id"):
        dst["arxiv_id"] = src["arxiv_id"]
    if not dst.get("doi") and src.get("doi"):
        dst["doi"] = src["doi"]
    if not dst.get("openalex_id") and src.get("openalex_id"):
        dst["openalex_id"] = src["openalex_id"]
    if not dst.get("published_date") and src.get("published_date"):
        dst["published_date"] = src["published_date"]
    elif dst.get("published_date") and src.get("published_date"):
        dst["published_date"] = max(str(dst["published_date"]), str(src["published_date"]))
    c_dst = _safe_int(dst.get("cited_by_count"))
    c_src = _safe_int(src.get("cited_by_count"))
    if c_dst is None and c_src is not None:
        dst["cited_by_count"] = c_src
    elif c_dst is not None and c_src is not None:
        dst["cited_by_count"] = max(c_dst, c_src)
    if len(src.get("abstract") or "") > len(dst.get("abstract") or ""):
        dst["abstract"] = src["abstract"]
    if (dst.get("venue") in ("", "OpenAlex") or str(dst.get("venue", "")).startswith("arXiv")) and src.get("venue") not in ("", "OpenAlex", None) and not str(src.get("venue", "")).startswith("arXiv"):
        dst["venue"] = src["venue"]
    if dst.get("year") is None and src.get("year") is not None:
        dst["year"] = src["year"]
    if not dst.get("authors") and src.get("authors"):
        dst["authors"] = list(src["authors"])
    dst["full_text_read"] = bool(dst.get("full_text_read") or src.get("full_text_read"))


def merge_and_deduplicate(
    raw_papers: List[Dict[str, Any]],
    current_year: Optional[int] = None,
    sort_mode: str = "relevance",
) -> List[Dict[str, Any]]:
    cur_yr = current_year or datetime.date.today().year
    by_key: Dict[str, Dict[str, Any]] = {}
    alias_to_key: Dict[str, str] = {}

    for p in raw_papers:
        if not isinstance(p, dict):
            continue
        title = str(p.get("title") or "").strip()
        doi = _norm_doi(p.get("doi"))
        arxiv_id = _extract_arxiv_id(p.get("arxiv_id"))
        if not arxiv_id and doi and "arxiv." in doi:
            arxiv_id = _extract_arxiv_id(doi)
        if not arxiv_id and isinstance(p.get("url"), str) and "arxiv.org" in p["url"].lower():
            arxiv_id = _extract_arxiv_id(p["url"])

        keys: List[str] = []
        if arxiv_id:
            keys.append(f"arxiv:{arxiv_id}")
        if doi:
            keys.append(f"doi:{doi}")
        nt = _norm_title(title)
        if nt:
            keys.append(f"title:{nt}")
        if not keys:
            continue

        norm_rec: Dict[str, Any] = {
            "title": title,
            "year": _safe_int(p.get("year")),
            "published_date": str(p.get("published_date")).strip() if p.get("published_date") else None,
            "authors": _as_str_list(p.get("authors")),
            "venue": str(p.get("venue") or "").strip(),
            "arxiv_id": arxiv_id,
            "doi": doi,
            "openalex_id": str(p.get("openalex_id")).strip() if p.get("openalex_id") else None,
            "url": str(p.get("url")).strip() if p.get("url") else (f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else None),
            "cited_by_count": _safe_int(p.get("cited_by_count")),
            "abstract": str(p.get("abstract") or "").strip(),
            "sources": list(dict.fromkeys(_as_str_list(p.get("sources")))),
            "matched_axes": list(dict.fromkeys(_as_str_list(p.get("matched_axes")))),
            "matched_queries": list(dict.fromkeys(_as_str_list(p.get("matched_queries")))),
            "full_text_read": bool(p.get("full_text_read", False)),
        }

        matched_primaries = list(dict.fromkeys(alias_to_key[k] for k in keys if k in alias_to_key and alias_to_key[k] in by_key))
        if not matched_primaries:
            primary = keys[0]
            by_key[primary] = norm_rec
            for k in keys:
                alias_to_key[k] = primary
        else:
            primary = matched_primaries[0]
            _merge_two(by_key[primary], norm_rec)
            # Transitive merge: collapse any secondary clusters into primary
            for sec in matched_primaries[1:]:
                if sec in by_key and sec != primary:
                    _merge_two(by_key[primary], by_key[sec])
                    del by_key[sec]
                    for ak, av in list(alias_to_key.items()):
                        if av == sec:
                            alias_to_key[ak] = primary
            for k in keys:
                alias_to_key[k] = primary

    enriched: List[Dict[str, Any]] = []
    for rec in by_key.values():
        stance = _detect_stance_signals(rec["title"], rec["abstract"])
        rec["time_bucket"] = _classify_time_bucket(rec.get("year"), cur_yr)
        rec["stance_signals"] = stance
        rec["is_critical_or_negative"] = len(stance) > 0
        rec["has_code_or_benchmark_hint"] = bool(CODE_OR_BENCHMARK_RE.search(f"{rec['title']} {rec['abstract']}"))
        enriched.append(rec)

    if sort_mode == "recent":
        enriched.sort(
            key=lambda r: (
                str(r.get("published_date") or (f"{r['year']}-00-00" if r.get("year") else "0000-00-00")),
                len(r["matched_axes"]),
                1 if r["is_critical_or_negative"] else 0,
            ),
            reverse=True,
        )
    elif sort_mode == "cited":
        enriched.sort(
            key=lambda r: (
                r["cited_by_count"] if r.get("cited_by_count") is not None else -1,
                len(r["matched_axes"]),
                r["year"] if r.get("year") is not None else 0,
            ),
            reverse=True,
        )
    else:
        enriched.sort(
            key=lambda r: (
                len(r["matched_axes"]),
                1 if r["is_critical_or_negative"] else 0,
                1 if r["time_bucket"] == "bleeding_edge" else 0,
                r["cited_by_count"] if r.get("cited_by_count") is not None else -1,
                r["year"] if r.get("year") is not None else 0,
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
    basin_paper_sets: Dict[str, Set[int]] = {}
    time_counts: Counter = Counter()
    source_counts: Counter = Counter()
    critical_count = 0
    full_text_count = 0
    code_hint_count = 0

    for idx, p in enumerate(papers):
        axes = _as_str_list(p.get("matched_axes")) or ["unspecified"]
        seen_basins_for_paper: Set[str] = set()
        for ax in axes:
            axis_counts[ax] += 1
            b = ax.split(":")[0].strip().lower()
            seen_basins_for_paper.add(b)
        for b in seen_basins_for_paper:
            base_basin_counts[b] += 1
            if b not in ("unspecified", "general"):
                basin_paper_sets.setdefault(b, set()).add(idx)

        time_counts[p.get("time_bucket") or "unknown"] += 1
        for src in (_as_str_list(p.get("sources")) or ["manual"]):
            source_counts[src] += 1
        if p.get("is_critical_or_negative"):
            critical_count += 1
        if p.get("full_text_read"):
            full_text_count += 1
        if p.get("has_code_or_benchmark_hint"):
            code_hint_count += 1

    warnings: List[str] = []
    total = len(papers)
    distinct_basins = len(basin_paper_sets)

    # Check high Jaccard overlap across supposedly distinct basins
    bnames = sorted(basin_paper_sets.keys())
    for i in range(len(bnames)):
        for j in range(i + 1, len(bnames)):
            s1, s2 = basin_paper_sets[bnames[i]], basin_paper_sets[bnames[j]]
            union = len(s1 | s2)
            if union >= 5:
                jacc = len(s1 & s2) / union
                if jacc > 0.7:
                    warnings.append(
                        f"High basin overlap (Jaccard={jacc:.2f}) between '{bnames[i]}' and '{bnames[j]}'; queries are returning near-identical papers."
                    )

    if mode == "wide_scan":
        if total < 30:
            warnings.append(f"Shallow wide scan: only {total} unique papers harvested (target 40-80 across >=3 basins before deep-reading 10-15 full texts).")
        if distinct_basins < 3:
            warnings.append(f"Low basin diversity: only {distinct_basins} distinct named basin(s) covered (target >=3 orthogonal basins).")
        if critical_count < 3:
            warnings.append(f"Echo-chamber risk: only {critical_count} critical/negative/critique paper(s) detected (target >=3-5 pro+contra balance; add negative/failure/critique queries).")
        if time_counts.get("bleeding_edge", 0) < 3:
            warnings.append(f"Scoop risk: only {time_counts.get('bleeding_edge', 0)} bleeding-edge paper(s) from the last 0-1 years.")
        if time_counts.get("foundational", 0) < 1:
            warnings.append("Missing foundational grounding: 0 papers >=4 years old found (use --snowball-top or classic queries to avoid reinventing prior work).")
    elif mode == "scoop_check":
        if total < 10:
            warnings.append(f"Thin Turn-5 scoop check: only {total} targeted papers retrieved (target 15-30 across direct + adjacent-field synonym queries).")
        if distinct_basins < 2:
            warnings.append(f"Single-terminology scoop check: only {distinct_basins} named query axis covered; add >=2 adjacent-subfield synonym queries.")
        if time_counts.get("bleeding_edge", 0) < 2:
            warnings.append(f"Weak recency scoop defense: only {time_counts.get('bleeding_edge', 0)} bleeding-edge paper(s) from the last 0-1 years.")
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


def render_markdown_table(papers: List[Dict[str, Any]], report: Dict[str, Any], limit: int = 50) -> str:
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
    qlist = list(raw_queries)
    if queries_file:
        qf_path = Path(queries_file)
        if not qf_path.exists():
            raise ValueError(f"queries file not found: {qf_path}")
        data = json.loads(qf_path.read_text(encoding="utf-8-sig"))
        if isinstance(data, list):
            for item in data:
                if isinstance(item, dict) and item.get("query"):
                    specs.append((str(item.get("axis") or item.get("basin") or "general").strip(), str(item["query"]).strip()))
                elif isinstance(item, str) and item.strip():
                    qlist.append(item.strip())
        elif isinstance(data, dict):
            for k, v in data.items():
                if isinstance(v, list):
                    for q in v:
                        if str(q).strip():
                            specs.append((str(k).strip(), str(q).strip()))
                elif isinstance(v, str) and v.strip():
                    specs.append((str(k).strip(), v.strip()))
        else:
            raise ValueError("queries file must be a JSON list or object.")

    for rq in qlist:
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
    p_search.add_argument("--arxiv-cats", default="", help="Optional comma-separated arXiv categories (e.g., cs.LG,cs.CL,cs.AI,stat.ML).")
    p_search.add_argument("--per-query", type=int, default=8, help="Max results per source per query (default: 8).")
    p_search.add_argument("--since-year", type=int, default=None, help="Optional lower publication year bound.")
    p_search.add_argument("--sort", choices=["relevance", "cited", "recent"], default="relevance", help="Sort priority.")
    p_search.add_argument("--snowball-top", type=int, default=0, help="Snowball backward/forward citations on top-K OpenAlex hits round-robin across basins.")
    p_search.add_argument("--mode", choices=["wide_scan", "scoop_check", "basin_jump"], default="wide_scan", help="Diversity quota mode.")
    p_search.add_argument("--sleep", type=float, default=0.5, help="Polite delay seconds for OpenAlex (arXiv automatically enforces >=3.0s).")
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
        merged = merge_and_deduplicate(raw_list, sort_mode="recent" if args.mode == "scoop_check" else "relevance")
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
    try:
        specs = _parse_query_specs(args.query, args.queries_file)
    except (ValueError, json.JSONDecodeError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    if not specs:
        print("ERROR: provide at least one --query or --queries-file.", file=sys.stderr)
        return 2

    sources = {s.strip().lower() for s in args.sources.split(",") if s.strip()}
    invalid_sources = sources - {"arxiv", "openalex"}
    if not sources or invalid_sources:
        print(f"ERROR: invalid --sources '{args.sources}'; allowed values: arxiv, openalex.", file=sys.stderr)
        return 2

    arxiv_cats = [c.strip() for c in args.arxiv_cats.split(",") if c.strip()]
    raw_papers: List[Dict[str, Any]] = []
    fetch_errors: List[str] = []

    for axis, q in specs:
        if "arxiv" in sources:
            ps, err = query_arxiv(q, axis=axis, max_results=args.per_query, since_year=args.since_year, sort=args.sort, categories=arxiv_cats)
            raw_papers.extend(ps)
            if err:
                fetch_errors.append(err)
        if "openalex" in sources:
            ps, err = query_openalex(q, axis=axis, max_results=args.per_query, since_year=args.since_year, sort=args.sort, sleep_sec=args.sleep)
            raw_papers.extend(ps)
            if err:
                fetch_errors.append(err)

    if args.snowball_top > 0 and "openalex" in sources:
        sb_papers, sb_errs = snowball_openalex(raw_papers, top_k=args.snowball_top, sleep_sec=args.sleep)
        raw_papers.extend(sb_papers)
        fetch_errors.extend(sb_errs)

    effective_sort = "recent" if (args.sort == "recent" or args.mode == "scoop_check") else args.sort
    merged = merge_and_deduplicate(raw_papers, sort_mode=effective_sort)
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
