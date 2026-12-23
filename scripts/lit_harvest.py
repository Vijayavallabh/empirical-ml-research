#!/usr/bin/env python3
"""Zero-dependency multi-axis literature & grey-lit harvester & diversity auditor (arXiv + OpenAlex + blogs/reports/OpenReview/repos).

Supports two subcommands:
1. `search` — Runs multiple axis/basin-tagged queries against public arXiv Atom API and
   OpenAlex Works API (no API keys required), optionally merges structured non-paper
   frontier sources (technical blogs, lab technical reports/system cards, OpenReview
   critiques, public repos/benchmarks via `--extra-sources`), honors arXiv rate limits
   with retries, supports per-query `arxiv_cats` overrides and automatically bypasses
   global ML `--arxiv-cats` on `bridge:*` and `*:synonym` axes, snowballs backward/forward
   citations across problem basins, deduplicates transitively by arXiv ID / DOI / URL /
   title, tags source types, time horizons, and critical/negative stance signals, and
   emits a diversity report + compact markdown triage table.
2. `audit-corpus` — Offline diversity & coverage check on a harvested JSON corpus
   (with optional `--extra-sources` merge) against `wide_scan`, `emergent_basins`,
   `fast_track`, `scoop_check`, `basin_jump`, or `bridge` quotas.
"""

import argparse
import datetime
import html
import json
import math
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

USER_AGENT = "empirical-ml-research-lit-harvest/6.0.0 (https://github.com/Vijayavallabh/empirical-ml-research)"

VALID_SOURCE_TYPES = {
    "paper",
    "tech_report",
    "blog",
    "openreview",
    "repo_or_benchmark",
    "other",
}

SOURCE_TYPE_ALIASES = {
    "paper": "paper",
    "preprint": "paper",
    "arxiv": "paper",
    "tech_report": "tech_report",
    "technical_report": "tech_report",
    "report": "tech_report",
    "system_card": "tech_report",
    "model_card": "tech_report",
    "whitepaper": "tech_report",
    "blog": "blog",
    "blog_post": "blog",
    "post": "blog",
    "essay": "blog",
    "writeup": "blog",
    "openreview": "openreview",
    "forum": "openreview",
    "discussion": "openreview",
    "repo_or_benchmark": "repo_or_benchmark",
    "repo": "repo_or_benchmark",
    "github": "repo_or_benchmark",
    "benchmark": "repo_or_benchmark",
    "leaderboard": "repo_or_benchmark",
    "other": "other",
}

SOURCE_TYPE_BADGES = {
    "tech_report": "[REPORT]",
    "blog": "[BLOG]",
    "openreview": "[OPENREVIEW]",
    "repo_or_benchmark": "[REPO]",
    "other": "[OTHER]",
}

ARXIV_STOPWORDS = {
    "a", "an", "the", "of", "in", "on", "at", "to", "for", "by",
    "from", "with", "as", "is", "are", "be", "do", "does", "that", "this",
}

BRIDGE_AXIS_PREFIXES = {
    "bridge",
    "cross_domain",
    "cross_domain_bridge",
    "distant_bridge",
    "distant_field",
    "analogy",
}

PROBE_AXIS_PREFIXES = {
    "probe",
    "lens",
    "sweep",
    "seed",
    "channel",
}

TRAJECTORY_AXIS_RE = re.compile(
    r"(?:^|[:_\-])(?:trajectory|evolution|history|historical|retrospective|lineage|dead[\s_-]?ends?|foundational|classics?)(?:$|[:_\-])",
    re.I,
)

META_AXES = {
    "unspecified",
    "general",
    "critique",
    "negative",
    "synonym",
    "synonyms",
    "baseline",
} | BRIDGE_AXIS_PREFIXES | PROBE_AXIS_PREFIXES

TITLE_CRITICAL_RE = re.compile(
    r"\b("
    r"fail(s|ed|ure|ing)?|flaw(s|ed)?|pitfall(s)?|myth(s)?|illusion(s)?|"
    r"mirage|fallacy|rethink(ing)?|re-?evaluat(e|ing|ion)|"
    r"debunk(ing|ed)?|critiqu(e|ing)|negative result(s)?|not enough|"
    r"brittle(ness)?|fragil(e|ity)|mislead(ing)?|spurious|"
    r"leakage|contaminat(ion|ed)|underperform(s|ed|ing)?|falls?\s+short|"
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
    r"no\s+better\s+than|no\s+(?:significant\s+)?(?:gain|improvement)|"
    r"underperform(s|ed|ing)?|falls?\s+short|contrary\s+to|"
    r"data\s+contamination|benchmark\s+leakage|evaluation\s+flaw(s)?|"
    r"spurious\s+correlation(s)?|debunk(ing|ed)?|illusion|mirage|fallacy|"
    r"pitfall(s)?|re-?evaluat(e|ing|ion)|"
    r"confound(?:ed|ing)\s+(?:by|effect|benchmark|evaluation|result|metric)|"
    r"overestimat(?:es?|ed|ing|ion)\s+(?:performance|accuracy|gain|capability|progress)|"
    r"rethink(?:ing)?\s+(?:the|standard|common|widely|current|conventional)|"
    r"(?:judge|eval(?:uation)?|length|position|verbosity|selection)\s+bias"
    r")\b",
    re.I,
)

CODE_OR_BENCHMARK_RE = re.compile(
    r"(github\.com|huggingface\.co|\bbenchmark\b|\bdataset\b|\bcode is available\b|\bopen-?source\b)",
    re.I,
)

# Strictly lowercase arXiv field prefix immediately followed by a non-space token
ARXIV_PREFIX_RE = re.compile(r"(?:^|[\s(])(?:all|ti|au|abs|co|jr|cat|rn|id):(?=\S)")
ARXIV_STRIP_PREFIX_RE = re.compile(r"(?:^|(?<=[\s(]))(?:all|ti|au|abs|co|jr|cat|rn|id):")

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


def _parse_bool(val: Any) -> bool:
    if isinstance(val, bool):
        return val
    if isinstance(val, (int, float)):
        return val != 0
    if isinstance(val, str):
        s = val.strip().lower()
        if s in ("true", "1", "yes", "y"):
            return True
        if s in ("false", "0", "no", "n", "", "null", "none"):
            return False
    return bool(val)


def _as_str_list(val: Any) -> List[str]:
    if val is None:
        return []
    if isinstance(val, str):
        s = val.strip()
        return [s] if s else []
    if isinstance(val, list):
        return [
            str(x).strip()
            for x in val
            if isinstance(x, (str, int, float)) and not isinstance(x, bool) and str(x).strip()
        ]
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
    m = re.search(r"(?<!\d)(\d{4}\.\d{4,5})(?:v\d+)?(?!\d)", s)
    if m:
        return m.group(1)
    s_clean = re.sub(
        r"^(?:https?://(?:dx\.)?doi\.org/)?(?:10\.48550/arxiv\.|https?://arxiv\.org/(?:abs|pdf)/|arxiv:)",
        "",
        s,
        flags=re.I,
    )
    m_old = re.search(r"(?<![a-z0-9.-])([a-z-]+(?:\.[a-z]{2})?/\d{7})(?:v\d+)?(?![a-z0-9])", s_clean, re.I)
    return m_old.group(1).lower() if m_old else None


def _is_arxiv_doi(doi: Optional[str]) -> bool:
    return bool(doi and doi.lower().startswith("10.48550/arxiv."))


def _norm_url(raw_url: Any) -> Optional[str]:
    if not raw_url or not isinstance(raw_url, str):
        return None
    s = raw_url.strip()
    if not s:
        return None
    try:
        parsed = urllib.parse.urlparse(s)
        if not parsed.scheme or not parsed.netloc:
            return s.rstrip("/").lower()
        host = parsed.netloc.lower()
        if host.startswith("www."):
            host = host[4:]
        path = parsed.path.rstrip("/")
        q_pairs = [
            (k, v)
            for k, v in urllib.parse.parse_qsl(parsed.query, keep_blank_values=False)
            if not k.lower().startswith("utm_") and k.lower() not in {"ref", "source"}
        ]
        query = urllib.parse.urlencode(sorted(q_pairs))
        return urllib.parse.urlunparse((parsed.scheme.lower(), host, path, "", query, ""))
    except Exception:
        return s.rstrip("/").lower()


def _norm_source_type(raw: Any, default: str = "paper", strict: bool = False) -> str:
    if raw is None or (isinstance(raw, str) and not raw.strip()):
        return default
    if not isinstance(raw, str):
        if strict:
            raise ValueError(f"source_type must be a string, got {type(raw).__name__}.")
        return default
    key = re.sub(r"[\s-]+", "_", raw.strip().lower())
    mapped = SOURCE_TYPE_ALIASES.get(key)
    if mapped is None:
        if strict:
            raise ValueError(f"Invalid source_type='{raw}'; expected one of {sorted(VALID_SOURCE_TYPES)}.")
        return "other"
    return mapped


def _dedup_ci(items: List[str]) -> List[str]:
    out: List[str] = []
    seen: Set[str] = set()
    for raw in items:
        s = re.sub(r"\s+", " ", str(raw).strip())
        if not s:
            continue
        lk = s.lower()
        if lk not in seen:
            seen.add(lk)
            out.append(s)
    return out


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


def _iso_date_key(val: Any, max_year: int = 2100) -> Optional[str]:
    if not isinstance(val, str):
        return None
    s = val.strip()
    m = re.match(r"^(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?$", s)
    if not m:
        return None
    y = int(m.group(1))
    if not (1900 <= y <= max_year):
        return None
    mo_s = m.group(2)
    dy_s = m.group(3)
    if mo_s is not None:
        mo_i = int(mo_s)
        if not (1 <= mo_i <= 12):
            return None
    if dy_s is not None:
        dy_i = int(dy_s)
        if not (1 <= dy_i <= 31):
            return None
    mo = mo_s or "00"
    dy = dy_s or "00"
    return f"{y:04d}-{mo}-{dy}"


def _norm_paradigm_era(val: Any) -> Optional[str]:
    if val is None or isinstance(val, bool):
        return None
    if isinstance(val, str):
        s = re.sub(r"\s+", " ", val.strip())
        return s or None
    if isinstance(val, list):
        parts = _as_str_list(val)
        return " -> ".join(parts) if parts else None
    return None


def _classify_time_bucket(year: Optional[int], current_year: int) -> str:
    yr = _safe_int(year)
    if yr is None or yr < 1900 or yr > current_year + 1:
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


def _axis_base(axis: str) -> str:
    raw = (axis or "").split(":", 1)[0].strip().lower()
    return re.sub(r"[^a-z0-9]+", "_", raw).strip("_")


def _strip_snowball_suffix(axis: str) -> str:
    ax = (axis or "").strip().lower()
    for suf in (":forward_cite", ":backward_ref"):
        if ax.endswith(suf):
            ax = ax[: -len(suf)]
    return ax


def _is_probe_axis(axis: str) -> bool:
    clean = _strip_snowball_suffix(axis)
    parts = clean.split(":", 1)
    return len(parts) == 2 and _axis_base(parts[0]) in PROBE_AXIS_PREFIXES and bool(parts[1].strip())


def _is_bridge_axis(axis: str) -> bool:
    segs = [re.sub(r"[^a-z0-9]+", "_", seg.strip().lower()).strip("_") for seg in (axis or "").split(":") if seg.strip()]
    return any(seg in BRIDGE_AXIS_PREFIXES for seg in segs)


def _should_bypass_global_arxiv_cats(axis: str) -> bool:
    if _is_bridge_axis(axis):
        return True
    segs = [re.sub(r"[^a-z0-9]+", "_", seg.strip().lower()).strip("_") for seg in (axis or "").split(":") if seg.strip()]
    return any(seg in {"synonym", "synonyms"} for seg in segs)


def _build_arxiv_clauses(tokens: List[str], drop_stopwords: bool) -> Tuple[List[str], int]:
    expr_parts: List[str] = []
    pending_op: Optional[str] = None
    term_count = 0
    open_parens = 0
    last_was_value = False

    for tok in tokens:
        raw = tok.strip()
        if not raw:
            continue
        # Match boolean operators STRICTLY case-sensitively so lowercase English 'not'/'or'/'and' stay search terms
        if raw in {"AND", "OR", "NOT", "ANDNOT"}:
            if raw in {"NOT", "ANDNOT"} and not last_was_value:
                raise ValueError(f"'{raw}' requires a preceding positive search term in arXiv queries.")
            if last_was_value:
                pending_op = "ANDNOT" if raw in {"NOT", "ANDNOT"} else raw
            continue
        if raw == "(":
            if last_was_value:
                expr_parts.append(pending_op or "AND")
                pending_op = None
            expr_parts.append("(")
            open_parens += 1
            last_was_value = False
            continue
        if raw == ")":
            if open_parens > 0 and last_was_value:
                expr_parts.append(")")
                open_parens -= 1
                last_was_value = True
            continue

        clause = ""
        if raw.startswith('"') and raw.endswith('"') and len(raw) > 2:
            inner = re.sub(r'[:()+^~/\\"]+', " ", raw[1:-1]).strip()
            if inner:
                clause = f'all:"{inner}"'
        else:
            clean = re.sub(r'^[\s:+()\[\]{}"\'^~/\\]+|[\s:+()\[\]{}"\'^~/\\]+$', "", raw)
            clean = re.sub(r'[:()\[\]{}"^~/\\]+', "", clean)
            if clean:
                if drop_stopwords and clean.lower() in ARXIV_STOPWORDS:
                    continue
                clause = f'all:"{clean}"' if "-" in clean else f"all:{clean}"

        if not clause:
            continue
        if last_was_value:
            expr_parts.append(pending_op or "AND")
        expr_parts.append(clause)
        pending_op = None
        term_count += 1
        last_was_value = True

    while open_parens > 0:
        if expr_parts and expr_parts[-1] == "(":
            expr_parts.pop()
            if expr_parts and expr_parts[-1] in {"AND", "OR", "ANDNOT"}:
                expr_parts.pop()
        else:
            expr_parts.append(")")
        open_parens -= 1
    return expr_parts, term_count


def _is_single_wrapped_paren(expr: str) -> bool:
    if not (expr.startswith("(") and expr.endswith(")")):
        return False
    depth = 0
    for idx, ch in enumerate(expr):
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0 and idx < len(expr) - 1:
                return False
    return depth == 0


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
        tokens = re.findall(r'"[^"]+"|[()]|[^\s()]+', q)
        expr_parts, term_count = _build_arxiv_clauses(tokens, drop_stopwords=True)
        if not expr_parts:
            expr_parts, term_count = _build_arxiv_clauses(tokens, drop_stopwords=False)

        if expr_parts:
            base = " ".join(expr_parts)
            base = re.sub(r"\(\s+", "(", base)
            base = re.sub(r"\s+\)", ")", base)
            if term_count > 1 and not _is_single_wrapped_paren(base):
                base = f"({base})"
        else:
            fallback = re.sub(r'[:()\[\]{}"^~/\\]+', " ", q).strip()
            if not fallback:
                return ""
            base = f'all:"{fallback}"'

    parts = [base]
    cats = [c.strip() for c in (categories or []) if c.strip()]
    if cats:
        cat_expr = " OR ".join(f"cat:{c}" for c in cats)
        parts.append(f"({cat_expr})")
    if since_year is not None:
        parts.append(f"submittedDate:[{int(since_year)}01010000 TO 999912312359]")
    return " AND ".join(parts)


def _clean_openalex_query(query: str) -> str:
    # Strip arXiv category filters (cat:cs.LG) cleanly without swallowing closing ')'
    cleaned = re.sub(r"(?:^|(?<=[\s(]))cat:[^\s)]+", " ", query or "")
    cleaned = ARXIV_STRIP_PREFIX_RE.sub("", cleaned)
    cleaned = re.sub(r"\bANDNOT\b", "NOT", cleaned)
    cleaned = re.sub(r"\(\s*\)", " ", cleaned)
    cleaned = re.sub(r"\(\s*(?:AND|OR|NOT)\b", "(", cleaned)
    cleaned = re.sub(r"\b(?:AND|OR|NOT)\s*\)", ")", cleaned)
    cleaned = re.sub(r"\b(?:AND|OR)\s+(?:AND|OR)\b", "AND", cleaned)
    cleaned = re.sub(r"^\s*(?:AND|OR)\b|\b(?:AND|OR|NOT)\s*$", "", cleaned)
    cleaned = re.sub(r"\(\s*\)", " ", cleaned)
    cleaned = re.sub(r"\(\s+", "(", cleaned)
    cleaned = re.sub(r"\s+\)", ")", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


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
                delay: Optional[float] = None
                if retry_after:
                    try:
                        parsed_ra = float(retry_after.strip())
                        if parsed_ra > 0:
                            delay = parsed_ra
                    except ValueError:
                        delay = None
                if delay is None:
                    delay = 2.0 ** (attempt + 1) + random.uniform(0.1, 0.5)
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
    try:
        search_q = build_arxiv_search_query(query, since_year=since_year, categories=categories)
        if not search_q:
            return [], f"arXiv query skipped ({axis}): empty search expression."
        params = urllib.parse.urlencode({
            "search_query": search_q,
            "start": 0,
            "max_results": clamped,
            "sortBy": sort_by,
            "sortOrder": "descending",
        })
        url = f"https://export.arxiv.org/api/query?{params}"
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
    oa_q = _clean_openalex_query(query)
    if not oa_q:
        return [], f"OpenAlex query skipped ({axis}): empty search expression."
    params: Dict[str, Any] = {
        "search": oa_q,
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
    """Snowball backward foundational refs and forward recent cites round-robin across problem basins."""
    snowballed: List[Dict[str, Any]] = []
    errors: List[str] = []
    clamped_per = min(max(int(per_seed), 1), 50)

    deduped_by_oa: Dict[str, Dict[str, Any]] = {}
    oa_axes: Dict[str, List[str]] = {}
    for p in papers:
        oa = p.get("openalex_id")
        if oa:
            oa_axes.setdefault(oa, []).extend(_as_str_list(p.get("matched_axes")))
            if oa not in deduped_by_oa:
                deduped_by_oa[oa] = p

    by_basin: Dict[str, List[Dict[str, Any]]] = {}
    for oa, p in deduped_by_oa.items():
        axes = list(dict.fromkeys(oa_axes.get(oa, [])))
        real_candidates = [_axis_base(ax) for ax in axes if _axis_base(ax) not in META_AXES]
        probe_candidates = [_strip_snowball_suffix(ax) for ax in axes if _is_probe_axis(ax)]
        bridge_candidates = [
            _strip_snowball_suffix(ax)
            for ax in axes
            if _is_bridge_axis(ax) and ":" in _strip_snowball_suffix(ax) and _strip_snowball_suffix(ax).split(":", 1)[1].strip()
        ]
        if real_candidates:
            basin = real_candidates[0]
        elif probe_candidates:
            basin = probe_candidates[0]
        elif bridge_candidates:
            basin = bridge_candidates[0]
        else:
            basin = _axis_base(axes[0]) if axes else "general"
        by_basin.setdefault(basin, []).append(p)
    for blist in by_basin.values():
        blist.sort(key=lambda r: (_safe_int(r.get("cited_by_count")) or 0), reverse=True)

    # Prefer real problem basins or explicit Stage-1 retrieval probes / bridge axes over bare meta-axes
    real_basins = [b for b in by_basin if b not in META_AXES]
    active_basins = real_basins if real_basins else list(by_basin.keys())
    basin_keys = sorted(
        active_basins,
        key=lambda b: (_safe_int(by_basin[b][0].get("cited_by_count")) or 0, len(by_basin[b]), b),
        reverse=True,
    )

    selected: List[Tuple[str, Dict[str, Any]]] = []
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

        fwd_url = f"https://api.openalex.org/works?{urllib.parse.urlencode({'filter': f'cites:{oa_short}', 'sort': 'publication_date:desc', 'per-page': clamped_per})}"
        try:
            raw = _http_get(fwd_url, min_host_interval=sleep_sec)
            snowballed.extend(
                parse_openalex_works(json.loads(raw.decode("utf-8")), axis=f"{seed_basin}:forward_cite", query=f"cites:{oa_short}")
            )
        except Exception as exc:
            errors.append(f"OpenAlex forward snowball failed ({oa_short}): {exc}")

        bwd_url = f"https://api.openalex.org/works?{urllib.parse.urlencode({'filter': f'cited_by:{oa_short}', 'sort': 'cited_by_count:desc', 'per-page': clamped_per})}"
        try:
            raw = _http_get(bwd_url, min_host_interval=sleep_sec)
            snowballed.extend(
                parse_openalex_works(json.loads(raw.decode("utf-8")), axis=f"{seed_basin}:backward_ref", query=f"cited_by:{oa_short}")
            )
        except Exception as exc:
            errors.append(f"OpenAlex backward snowball failed ({oa_short}): {exc}")

    return snowballed, errors


def _ids_conflict(a: Dict[str, Any], b: Dict[str, Any]) -> bool:
    if a.get("arxiv_id") and b.get("arxiv_id") and a["arxiv_id"] != b["arxiv_id"]:
        return True
    da, db = a.get("doi"), b.get("doi")
    if da and db and da != db:
        if not (_is_arxiv_doi(da) or _is_arxiv_doi(db)):
            return True
    # Keep papers distinct from same-title OpenReview threads, blog posts, repos, or distinct-URL tech reports
    sta = _norm_source_type(a.get("source_type"), default="paper")
    stb = _norm_source_type(b.get("source_type"), default="paper")
    if sta != stb and "other" not in (sta, stb):
        distinct_grey = {"blog", "openreview", "repo_or_benchmark"}
        if sta in distinct_grey or stb in distinct_grey:
            return True
        if {sta, stb} == {"paper", "tech_report"}:
            ua, ub = _norm_url(a.get("url")), _norm_url(b.get("url"))
            if ua and ub and ua != ub:
                return True
    # Protect distinct non-paper web URLs (blogs/reports/repos) from false title-only collisions
    if not (a.get("arxiv_id") or b.get("arxiv_id") or da or db):
        ua, ub = _norm_url(a.get("url")), _norm_url(b.get("url"))
        if ua and ub and ua != ub:
            return True
    return False


def _merge_two(dst: Dict[str, Any], src: Dict[str, Any]) -> None:
    dst["sources"] = list(dict.fromkeys(dst["sources"] + src["sources"]))
    dst["matched_axes"] = list(dict.fromkeys(dst["matched_axes"] + src["matched_axes"]))
    dst["matched_queries"] = list(dict.fromkeys(dst["matched_queries"] + src["matched_queries"]))
    dst["matched_concepts"] = _dedup_ci(dst.get("matched_concepts", []) + src.get("matched_concepts", []))
    dst["matched_assumptions"] = _dedup_ci(dst.get("matched_assumptions", []) + src.get("matched_assumptions", []))
    merged_eb = _dedup_ci(dst.get("emergent_basins", []) + src.get("emergent_basins", []))
    if merged_eb or "emergent_basins" in dst or "emergent_basins" in src:
        dst["emergent_basins"] = merged_eb
    if not dst.get("paradigm_era") and src.get("paradigm_era"):
        dst["paradigm_era"] = src["paradigm_era"]
    if dst.get("source_type", "paper") == "other" and src.get("source_type") not in (None, "", "other"):
        dst["source_type"] = src["source_type"]
    if not dst.get("arxiv_id") and src.get("arxiv_id"):
        dst["arxiv_id"] = src["arxiv_id"]
    if not dst.get("doi") and src.get("doi"):
        dst["doi"] = src["doi"]
    elif _is_arxiv_doi(dst.get("doi")) and src.get("doi") and not _is_arxiv_doi(src.get("doi")):
        dst["doi"] = src["doi"]
    if not dst.get("openalex_id") and src.get("openalex_id"):
        dst["openalex_id"] = src["openalex_id"]
    if not dst.get("url") and src.get("url"):
        dst["url"] = src["url"]
    if not dst.get("published_date") and src.get("published_date"):
        dst["published_date"] = src["published_date"]
    elif dst.get("published_date") and src.get("published_date"):
        dk = _iso_date_key(dst["published_date"])
        sk = _iso_date_key(src["published_date"])
        if dk and sk:
            if sk > dk:
                dst["published_date"] = src["published_date"]
        elif sk and not dk:
            dst["published_date"] = src["published_date"]
    dst_iso = _iso_date_key(dst.get("published_date"))
    if dst_iso:
        pd_yr = _safe_int(dst_iso[:4])
        cur_y = _safe_int(dst.get("year"))
        if pd_yr is not None and (cur_y is None or pd_yr > cur_y):
            dst["year"] = pd_yr
    if src.get("year") is not None:
        cur_y = _safe_int(dst.get("year"))
        if cur_y is None or (not dst_iso and src["year"] > cur_y):
            dst["year"] = src["year"]
    c_dst = _safe_int(dst.get("cited_by_count"))
    c_src = _safe_int(src.get("cited_by_count"))
    if c_dst is None and c_src is not None:
        dst["cited_by_count"] = c_src
    elif c_dst is not None and c_src is not None:
        dst["cited_by_count"] = max(c_dst, c_src)
    if len(src.get("abstract") or "") > len(dst.get("abstract") or ""):
        dst["abstract"] = src["abstract"]
    if (
        (dst.get("venue") in ("", "OpenAlex") or str(dst.get("venue", "")).startswith("arXiv"))
        and src.get("venue") not in ("", "OpenAlex", None)
        and not str(src.get("venue", "")).startswith("arXiv")
    ):
        dst["venue"] = src["venue"]
    if not dst.get("authors") and src.get("authors"):
        dst["authors"] = list(src["authors"])
    dst["full_text_read"] = bool(dst.get("full_text_read") or src.get("full_text_read"))
    if src.get("_manual_critical"):
        dst["_manual_critical"] = True


def merge_and_deduplicate(
    raw_papers: List[Dict[str, Any]],
    current_year: Optional[int] = None,
    sort_mode: str = "relevance",
) -> List[Dict[str, Any]]:
    cur_yr = current_year or datetime.date.today().year
    by_key: Dict[str, Dict[str, Any]] = {}
    alias_to_keys: Dict[str, List[str]] = {}

    for rec_idx, p in enumerate(raw_papers):
        if not isinstance(p, dict):
            continue
        title = str(p.get("title") or "").strip()
        doi = _norm_doi(p.get("doi"))
        arxiv_id = _extract_arxiv_id(p.get("arxiv_id"))
        if not arxiv_id and doi and "arxiv." in doi:
            arxiv_id = _extract_arxiv_id(doi)
        if not arxiv_id and isinstance(p.get("url"), str) and "arxiv.org" in p["url"].lower():
            arxiv_id = _extract_arxiv_id(p["url"])

        id_keys: List[str] = []
        if arxiv_id:
            id_keys.append(f"arxiv:{arxiv_id}")
        if doi:
            id_keys.append(f"doi:{doi}")
        norm_u = _norm_url(p.get("url"))
        if norm_u:
            id_keys.append(f"url:{norm_u}")
        nt = _norm_title(title)
        title_key = f"title:{nt}" if len(nt) >= 15 else (f"title:{nt}" if nt and not id_keys else None)
        if not id_keys and not title_key:
            continue

        pub_date = str(p.get("published_date")).strip() if p.get("published_date") else None
        iso_pd = _iso_date_key(pub_date)
        yr_val = _safe_int(p.get("year"))
        if yr_val is None and iso_pd:
            yr_val = _safe_int(iso_pd[:4])
        norm_rec: Dict[str, Any] = {
            "title": title,
            "source_type": _norm_source_type(p.get("source_type"), default="paper"),
            "year": yr_val,
            "published_date": pub_date,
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
            "matched_concepts": _dedup_ci(_as_str_list(p.get("matched_concepts"))),
            "matched_assumptions": _dedup_ci(_as_str_list(p.get("matched_assumptions"))),
            "emergent_basins": _dedup_ci(_as_str_list(p.get("emergent_basins")) + _as_str_list(p.get("basin"))),
            "paradigm_era": _norm_paradigm_era(p.get("paradigm_era") if p.get("paradigm_era") is not None else p.get("era")),
            "full_text_read": _parse_bool(p.get("full_text_read", False)),
            "_manual_critical": _parse_bool(p.get("is_critical_or_negative", False)),
        }

        # Match hard IDs first across all non-conflicting primaries; fall back to title match if IDs/source_type do not conflict
        matched_primaries: List[str] = []
        for k in id_keys:
            for cand in alias_to_keys.get(k, []):
                if cand in by_key and cand not in matched_primaries and not _ids_conflict(by_key[cand], norm_rec):
                    matched_primaries.append(cand)
        if title_key:
            for cand in alias_to_keys.get(title_key, []):
                if cand in by_key and cand not in matched_primaries and not _ids_conflict(by_key[cand], norm_rec):
                    matched_primaries.append(cand)

        all_keys = list(id_keys) + ([title_key] if title_key else [])

        if not matched_primaries:
            primary = all_keys[0] if all_keys[0] not in by_key else f"{all_keys[0]}#{rec_idx}"
            by_key[primary] = norm_rec
            for k in all_keys:
                bucket = alias_to_keys.setdefault(k, [])
                if primary not in bucket:
                    bucket.append(primary)
        else:
            primary = matched_primaries[0]
            _merge_two(by_key[primary], norm_rec)
            for sec in matched_primaries[1:]:
                if sec in by_key and sec != primary and not _ids_conflict(by_key[primary], by_key[sec]):
                    _merge_two(by_key[primary], by_key[sec])
                    del by_key[sec]
                    for ak, avs in alias_to_keys.items():
                        if sec in avs:
                            alias_to_keys[ak] = list(dict.fromkeys(primary if x == sec else x for x in avs))
            for k in all_keys:
                bucket = alias_to_keys.setdefault(k, [])
                if primary not in bucket:
                    bucket.append(primary)

    enriched: List[Dict[str, Any]] = []
    for rec in by_key.values():
        manual_crit = bool(rec.pop("_manual_critical", False))
        stance = _detect_stance_signals(rec["title"], rec["abstract"])
        rec["time_bucket"] = _classify_time_bucket(rec.get("year"), cur_yr)
        rec["stance_signals"] = stance
        rec["is_critical_or_negative"] = (len(stance) > 0) or manual_crit
        rec["has_code_or_benchmark_hint"] = bool(CODE_OR_BENCHMARK_RE.search(f"{rec['title']} {rec['abstract']}"))
        enriched.append(rec)

    if sort_mode == "recent":
        enriched.sort(
            key=lambda r: (
                _iso_date_key(r.get("published_date"), max_year=cur_yr + 1) or (f"{int(r['year']):04d}-00-00" if _safe_int(r.get("year")) is not None and 1900 <= int(r["year"]) <= cur_yr + 1 else "0000-00-00"),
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


def _count_effective_basins(basin_paper_sets: Dict[str, Set[int]], overlap_edges: List[Tuple[str, str]]) -> int:
    """Count connected components of basins after merging pairs with >0.7 Jaccard overlap."""
    parent = {b: b for b in basin_paper_sets}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in overlap_edges:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra
    return len({find(b) for b in basin_paper_sets})


def _find_overlap_edges(sets_map: Dict[str, Set[int]]) -> List[Tuple[str, str, float]]:
    names = sorted(sets_map.keys())
    edges: List[Tuple[str, str, float]] = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            s1, s2 = sets_map[names[i]], sets_map[names[j]]
            union = len(s1 | s2)
            if union >= 1:
                jacc = len(s1 & s2) / union
                if (union >= 2 and jacc > 0.7) or (s1 == s2):
                    edges.append((names[i], names[j], jacc))
    return edges


def audit_corpus_diversity(
    papers: List[Dict[str, Any]],
    mode: str = "wide_scan",
    current_year: Optional[int] = None,
) -> Dict[str, Any]:
    cur_yr = current_year or datetime.date.today().year
    axis_counts: Counter = Counter()
    base_basin_counts: Counter = Counter()
    concept_counts: Counter = Counter()
    assumption_counts: Counter = Counter()
    basin_paper_sets: Dict[str, Set[int]] = {}
    probe_paper_sets: Dict[str, Set[int]] = {}
    bridge_sub_sets: Dict[str, Set[int]] = {}
    emergent_basin_sets: Dict[str, Set[int]] = {}
    clustered_indices: Set[int] = set()
    scoop_axis_sets: Dict[str, Set[int]] = {}
    time_counts: Counter = Counter()
    source_counts: Counter = Counter()
    source_type_counts: Counter = Counter()
    critical_count = 0
    full_text_count = 0
    code_hint_count = 0
    bridge_paper_indices: Set[int] = set()
    trajectory_indices: Set[int] = set()
    years_seen: List[int] = []
    out_of_range_years: List[int] = []

    for idx, p in enumerate(papers):
        axes = _as_str_list(p.get("matched_axes")) or ["unspecified"]
        seen_bases: Set[str] = set()
        for ax in axes:
            axis_counts[ax] += 1
            b = _axis_base(ax)
            seen_bases.add(b)
            stripped_ax = _strip_snowball_suffix(ax)
            if TRAJECTORY_AXIS_RE.search(stripped_ax):
                trajectory_indices.add(idx)
            if _is_bridge_axis(ax):
                bridge_paper_indices.add(idx)
                if ":" in stripped_ax and stripped_ax.split(":", 1)[1].strip():
                    bridge_sub_sets.setdefault(stripped_ax, set()).add(idx)
            if _is_probe_axis(ax):
                probe_paper_sets.setdefault(stripped_ax, set()).add(idx)
            if stripped_ax and stripped_ax not in ("unspecified", "general"):
                scoop_axis_sets.setdefault(stripped_ax, set()).add(idx)
        for b in seen_bases:
            base_basin_counts[b] += 1
            if b not in META_AXES:
                basin_paper_sets.setdefault(b, set()).add(idx)

        raw_eb = _dedup_ci(_as_str_list(p.get("emergent_basins")) + _as_str_list(p.get("basin")))
        if raw_eb:
            for eb in raw_eb:
                eb_base = _axis_base(eb)
                eb_slug = re.sub(r"[^a-z0-9]+", "_", eb.strip().lower()).strip("_")
                if eb_slug and eb_base not in META_AXES and eb_slug not in META_AXES and not _is_probe_axis(eb) and not _is_bridge_axis(eb):
                    emergent_basin_sets.setdefault(eb_slug, set()).add(idx)
                    clustered_indices.add(idx)

        for cp in _dedup_ci(_as_str_list(p.get("matched_concepts"))):
            concept_counts[cp.lower()] += 1
        for asm in _dedup_ci(_as_str_list(p.get("matched_assumptions"))):
            assumption_counts[asm.lower()] += 1

        tb = p.get("time_bucket") or _classify_time_bucket(p.get("year"), cur_yr)
        yr_val = _safe_int(p.get("year"))
        if yr_val is not None:
            if 1900 <= yr_val <= cur_yr + 1:
                years_seen.append(yr_val)
            else:
                out_of_range_years.append(yr_val)
                tb = "unknown"
        time_counts[tb] += 1
        if tb == "foundational" or _norm_paradigm_era(p.get("paradigm_era") if p.get("paradigm_era") is not None else p.get("era")):
            trajectory_indices.add(idx)
        for src in (_as_str_list(p.get("sources")) or ["manual"]):
            source_counts[src] += 1
        st = _norm_source_type(p.get("source_type"), default="paper")
        source_type_counts[st] += 1
        if p.get("is_critical_or_negative"):
            critical_count += 1
        if p.get("full_text_read"):
            full_text_count += 1
        if p.get("has_code_or_benchmark_hint"):
            code_hint_count += 1

    warnings: List[str] = []
    if out_of_range_years:
        warnings.append(
            f"Out-of-range publication year(s) ignored in time-horizon audit ({sorted(set(out_of_range_years))[:5]}); expected 1900..{cur_yr + 1}."
        )
    total = len(papers)
    non_paper_sources = sum(v for k, v in source_type_counts.items() if k != "paper")
    paper_sources = source_type_counts.get("paper", 0)
    era_span_years = (max(years_seen) - min(years_seen)) if len(years_seen) >= 2 else 0

    clustering_stage = mode
    if mode == "scoop_check":
        active_sets = scoop_axis_sets
    elif mode == "fast_track":
        active_sets = scoop_axis_sets
    elif mode == "bridge":
        active_sets = bridge_sub_sets or basin_paper_sets
    elif mode == "emergent_basins":
        active_sets = emergent_basin_sets
        clustering_stage = "bottom_up_emergent_basins"
    elif mode == "wide_scan":
        if probe_paper_sets and not basin_paper_sets:
            active_sets = probe_paper_sets
            clustering_stage = "unanchored_wide_scan"
        elif probe_paper_sets and basin_paper_sets:
            # Never union probes and pre-tagged basins into one inflated count; audit basins separately and warn
            active_sets = basin_paper_sets
            clustering_stage = "mixed_wide_scan"
            warnings.append(
                "Mixed Stage-1 axes detected: corpus combines pre-tagged topic basins with unanchored 'probe:*' lenses. Keep Stage 1 strictly unanchored ('probe:*' / 'seed:*') and defer topic basin labels to Stage 2 ('emergent_basins')."
            )
        else:
            active_sets = basin_paper_sets
            clustering_stage = "pretagged_wide_scan"
    elif mode == "basin_jump":
        active_sets = {**basin_paper_sets, **bridge_sub_sets} or probe_paper_sets
    else:
        active_sets = basin_paper_sets

    # Check high Jaccard overlap across supposedly distinct basins/axes (incl. identical small sets)
    raw_overlap = _find_overlap_edges(active_sets)
    overlap_edges: List[Tuple[str, str]] = [(a, b) for a, b, _ in raw_overlap]
    for a, b, jacc in raw_overlap:
        lbl = "retrieval-probe" if clustering_stage == "unanchored_wide_scan" else "basin"
        warnings.append(
            f"High {lbl} overlap (Jaccard={jacc:.2f}) between '{a}' and '{b}'; queries are returning near-identical papers."
        )

    distinct_basins = _count_effective_basins(active_sets, overlap_edges)
    probe_overlap = [(a, b) for a, b, _ in _find_overlap_edges(probe_paper_sets)]
    distinct_retrieval_probes = _count_effective_basins(probe_paper_sets, probe_overlap)

    if mode == "wide_scan":
        if total < 30:
            warnings.append(
                f"Shallow wide scan: only {total} unique sources harvested (target 40-80 papers + 10-20 blogs/reports/OpenReview/repos via parallel ml-frontier-scout subagents before bottom-up Stage-2 clustering and full-text reading)."
            )
        if total >= 30 and paper_sources < 20:
            warnings.append(
                f"Low peer-reviewed/preprint paper share in wide_scan: only {paper_sources}/{total} sources are papers; keep academic paper grounding >=20 alongside grey-lit blogs/reports."
            )
        if non_paper_sources == 0:
            warnings.append(
                "No non-paper frontier sources (blogs, lab technical reports, OpenReview critiques, or public repos) merged; pair papers with 10-20 high-signal grey-lit sources via parallel scouts + --extra-sources."
            )
        if distinct_basins < 3:
            if clustering_stage == "unanchored_wide_scan":
                warnings.append(
                    f"Narrow Stage-1 exploratory sweep: only {distinct_basins} effective non-overlapping retrieval probe(s) covered (target >=3 distinct probe lenses such as probe:landscape, probe:bleeding_edge, probe:critique, probe:synonym, probe:reports_blogs)."
                )
            else:
                warnings.append(
                    f"Low basin diversity: only {distinct_basins} effective non-overlapping problem basin(s) covered (prefer unanchored Stage-1 retrieval probes like probe:landscape/probe:critique/probe:synonym and discover emergent basins bottom-up at Stage 2; bare meta-axes like 'critique'/'bridge' do not count)."
                )
        if len(concept_counts) < 2:
            warnings.append(
                f"Weak concept-space decomposition: only {len(concept_counts)} concept_primitive(s) tagged in wide_scan (pass structured {{axis, concept_primitive, target_assumption, query}} entries via --queries-file to search in first-principles concept space)."
            )
        if critical_count < 3:
            warnings.append(
                f"Echo-chamber risk: only {critical_count} critical/negative/critique source(s) detected (target >=3-5 pro+contra balance; add negative/failure/critique queries)."
            )
        if time_counts.get("bleeding_edge", 0) < 3:
            warnings.append(f"Scoop risk: only {time_counts.get('bleeding_edge', 0)} bleeding-edge source(s) from the last 0-1 years.")
        if time_counts.get("foundational", 0) < 2:
            warnings.append(
                f"Shallow historical trajectory: only {time_counts.get('foundational', 0)} foundational source(s) (>=4 years old) found (target >=2 classics/retrospectives via probe:trajectory or --snowball-top to reconstruct multi-era field evolution)."
            )
        if total >= 10 and era_span_years < 4:
            warnings.append(
                f"Narrow time horizon (era_span_years={era_span_years} < 4): span multiple eras (>=4 years) via probe:trajectory and classic snowballs so ideation reasons from field evolution rather than recent-arXiv-only snapshots."
            )
    elif mode == "emergent_basins":
        if not emergent_basin_sets:
            warnings.append(
                "No bottom-up emergent basins tagged on corpus records ('emergent_basins' or 'basin'); cluster the Stage-1 corpus dynamically from observed causal levers before auditing."
            )
        else:
            if distinct_basins < 2:
                warnings.append(
                    f"Low emergent basin separation: only {distinct_basins} effective non-overlapping corpus-derived basin(s) found (Jaccard < 0.7); verify whether Stage-1 retrieval missed a synonym/critique/grey-lit channel before assuming the space has only one lever."
                )
            clustered_ratio = (len(clustered_indices) / total) if total > 0 else 0.0
            if total >= 5 and clustered_ratio < 0.70:
                warnings.append(
                    f"Sparse emergent-basin clustering: only {len(clustered_indices)}/{total} ({clustered_ratio * 100:.0f}%) sources carry valid 'emergent_basins' tags (target >=70% corpus coverage so bottom-up clusters reflect the full Stage-1 harvest)."
                )
            if total >= 10:
                tiny_clusters = sorted(k for k, v in emergent_basin_sets.items() if len(v) < 3)
                if tiny_clusters:
                    warnings.append(
                        f"Micro-cluster risk in emergent_basins: {tiny_clusters} contain <3 source(s) each; verify these represent genuine causal levers rather than isolated single-paper splinters."
                    )
        if critical_count < 3:
            warnings.append(
                f"Echo-chamber risk across emergent basins: only {critical_count} critical/negative/critique source(s) detected."
            )
        if non_paper_sources == 0:
            warnings.append(
                "No non-paper frontier sources (blogs, lab reports, OpenReview, or repos) present in the clustered corpus."
            )
    elif mode == "scoop_check":
        if total < 10:
            warnings.append(
                f"Thin Stage-4/Step-2 scoop check: only {total} targeted sources retrieved (target 15-30 across direct + concept-space + inverse-claim queries)."
            )
        if non_paper_sources == 0:
            warnings.append(
                "No non-paper sources (lab blogs, technical reports, OpenReview threads, or GitHub repos) checked in scoop_check; recent un-arXived scoops often appear first outside arXiv."
            )
        if distinct_basins < 2:
            warnings.append(
                f"Single-terminology scoop check: only {distinct_basins} distinct non-overlapping query axis covered; add >=2 adjacent-subfield concept-space/synonym queries."
            )
        if len(concept_counts) < 2:
            warnings.append(
                f"Weak concept-space scoop check: only {len(concept_counts)} concept_primitive(s) tagged; include brand-free domain-neutral and assumption-falsification queries."
            )
        if time_counts.get("bleeding_edge", 0) < 2:
            warnings.append(f"Weak recency scoop defense: only {time_counts.get('bleeding_edge', 0)} bleeding-edge source(s) from the last 0-1 years.")
        if len(trajectory_indices) == 0:
            warnings.append(
                "No historical dead-end or foundational precedent checked in scoop_check; include >=1 historical dead-end query (since_year: null / *:dead_end) to verify you aren't reviving a known 5-15 yr dead end."
            )
    elif mode == "basin_jump":
        if total < 10:
            warnings.append(f"Thin basin-jump scan: only {total} sources retrieved in the new basin/anomaly space (target 10-25).")
        if distinct_basins < 1:
            warnings.append("No real problem basin, bridge:<donor>, or probe:<lens> axis tagged in basin_jump scan (only general/meta axes found).")
        if non_paper_sources == 0:
            warnings.append(
                "No non-paper frontier sources (blogs, lab reports, OpenReview, or GitHub/benchmark issues) included in basin_jump scan; check grey-lit channels in the new basin/anomaly space."
            )
        if len(concept_counts) < 1:
            warnings.append("No concept_primitive tagged in basin_jump scan; decompose jump queries into first-principles concept primitives.")
        if critical_count < 1:
            warnings.append("No negative/critique sources found in the new basin; verify whether this anomaly is already documented.")
    elif mode == "fast_track":
        if total < 8:
            warnings.append(
                f"Thin fast-track scan: only {total} targeted source(s) retrieved (target 8-20 closest prior attempts, historical dead ends, and grey-lit checks)."
            )
        if non_paper_sources == 0:
            warnings.append(
                "No non-paper sources (blogs, lab reports, OpenReview, or GitHub repos) checked in fast_track; check grey-lit channels for known baselines or failure reports."
            )
        if len(concept_counts) < 1:
            warnings.append(
                "No concept_primitive tagged in fast_track scan; strip the anomaly/hunch to at least 1 domain-neutral concept primitive."
            )
        if critical_count < 1 and len(trajectory_indices) < 1:
            warnings.append(
                "No critical/negative or historical precedent sources in fast_track; include >=1 historical dead-end or critique query (since_year: null / *:dead_end)."
            )
    elif mode == "bridge":
        if total < 5:
            warnings.append(f"Thin Stage-2 distant-field bridge harvest: only {total} source(s) retrieved (target >=5-15 donor-field papers/reports).")
        if len(bridge_paper_indices) < 3:
            warnings.append(f"Few bridge-tagged sources ({len(bridge_paper_indices)}); tag distant-field queries with 'bridge:<donor_concept>'.")
        if len(concept_counts) < 1:
            warnings.append("No concept_primitive tagged in bridge harvest; strip ML jargon to an abstract concept primitive before searching donor fields.")

    return {
        "mode": mode,
        "clustering_stage": clustering_stage,
        "total_unique_papers": total,
        "paper_sources": paper_sources,
        "non_paper_sources": non_paper_sources,
        "source_type_counts": dict(source_type_counts),
        "distinct_basins": distinct_basins,
        "distinct_retrieval_probes": distinct_retrieval_probes,
        "clustered_papers": len(clustered_indices),
        "unclustered_papers": total - len(clustered_indices),
        "emergent_basin_counts": {k: len(v) for k, v in emergent_basin_sets.items()},
        "raw_named_basins": len(active_sets),
        "bridge_papers": len(bridge_paper_indices),
        "trajectory_sources": len(trajectory_indices),
        "era_span_years": era_span_years,
        "concept_primitives_covered": len(concept_counts),
        "concept_counts": dict(concept_counts),
        "target_assumptions_covered": len(assumption_counts),
        "assumption_counts": dict(assumption_counts),
        "basin_counts": dict(base_basin_counts),
        "axis_counts": dict(axis_counts),
        "time_buckets": dict(time_counts),
        "source_counts": dict(source_counts),
        "critical_or_negative_papers": critical_count,
        "code_or_benchmark_hint_papers": code_hint_count,
        "full_text_read_papers": full_text_count,
        "warnings": warnings,
    }


def render_markdown_table(papers: List[Dict[str, Any]], report: Dict[str, Any], limit: int = 100) -> str:
    has_concepts = any(p.get("matched_concepts") for p in papers)
    has_emergent = (report.get("mode") == "emergent_basins") or any(p.get("emergent_basins") for p in papers)
    cstage = report.get("clustering_stage", report["mode"])
    if cstage == "unanchored_wide_scan":
        eff_label = "Effective retrieval probes"
    elif cstage == "bottom_up_emergent_basins":
        eff_label = "Effective emergent basins"
    elif report.get("mode") == "scoop_check":
        eff_label = "Effective query axes"
    else:
        eff_label = "Effective basins/axes"
    lines = [
        f"# Literature & Frontier Harvest Summary ({report['mode']} | {cstage})",
        "",
        f"- **Total unique sources:** {report['total_unique_papers']} (papers={report.get('paper_sources', report['total_unique_papers'])}, blogs/reports/other={report.get('non_paper_sources', 0)}) | **{eff_label}:** {report['distinct_basins']} | **Concept primitives:** {report.get('concept_primitives_covered', 0)} | **Bridge:** {report.get('bridge_papers', 0)}",
        f"- **Source types:** {report.get('source_type_counts', {})} | **Time buckets:** {report['time_buckets']} | **Era span:** {report.get('era_span_years', 0)} yrs (trajectory sources={report.get('trajectory_sources', 0)})",
        f"- **Critical/negative stance:** {report['critical_or_negative_papers']} | **Code/benchmark hints:** {report['code_or_benchmark_hint_papers']}",
    ]
    if report["warnings"]:
        lines.append("- **Diversity warnings:**")
        for w in report["warnings"]:
            lines.append(f"  - {w}")
    headers = ["#", "Year", "Cites", "Basins/Axes"]
    aligns = [":---:", ":---:", ":---:", ":---"]
    if has_emergent:
        headers.append("Emergent Basins")
        aligns.append(":---")
    if has_concepts:
        headers.append("Concept Primitives")
        aligns.append(":---")
    headers.extend(["Stance", "Type / Venue", "Title & Link"])
    aligns.extend([":---:", ":---", ":---"])
    lines.extend([
        "",
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(aligns) + " |",
    ])
    for idx, p in enumerate(papers[:limit], start=1):
        yr = p.get("year") or "?"
        cites = p["cited_by_count"] if p.get("cited_by_count") is not None else "-"
        axes = re.sub(r"\s+", " ", ", ".join(p.get("matched_axes") or [])).replace("|", "/").replace("`", "'").strip()
        axes_cell = f"`{axes}`" if axes else "-"
        stance = "CRIT/NEG" if p.get("is_critical_or_negative") else "std"
        st = _norm_source_type(p.get("source_type"), default="paper")
        badge = SOURCE_TYPE_BADGES.get(st, "")
        raw_venue = re.sub(r"\s+", " ", str(p.get("venue") or "")).replace("|", "/")
        venue = f"{badge} {raw_venue}".strip()[:32] if badge else raw_venue[:28]
        title = re.sub(r"\s+", " ", str(p.get("title") or "")).replace("|", "/").replace("[", r"\[").replace("]", r"\]")
        url = str(p.get("url") or "").replace("|", "%7C").replace(")", "%29").replace(" ", "%20")
        tlink = f"[{title}]({url})" if url else title
        row = [str(idx), str(yr), str(cites), axes_cell]
        if has_emergent:
            ebs = re.sub(r"\s+", " ", ", ".join(p.get("emergent_basins") or [])).replace("|", "/").replace("`", "'").strip()
            row.append(f"`{ebs}`" if ebs else "-")
        if has_concepts:
            raw_c = "; ".join(re.sub(r"\s+", " ", str(c)).replace("|", "/") for c in (p.get("matched_concepts") or []))
            concepts = (raw_c[:60] + "...") if len(raw_c) > 63 else (raw_c or "-")
            row.append(concepts)
        row.extend([stance, venue, tlink])
        lines.append("| " + " | ".join(row) + " |")
    if len(papers) > limit:
        lines.append("")
        lines.append(f"*(Showing top {limit} of {len(papers)} sources; inspect full JSON or pass `--md-limit {len(papers)}` to view all.)*")
    return "\n".join(lines) + "\n"


def _load_extra_sources(extra_paths: List[str]) -> List[Dict[str, Any]]:
    """Load structured non-paper frontier sources (blogs, lab reports, OpenReview, repos) from JSON files."""
    loaded: List[Dict[str, Any]] = []
    for path_str in extra_paths:
        p = Path(path_str)
        if not p.exists():
            raise ValueError(f"--extra-sources file not found: {p}")
        data = json.loads(p.read_text(encoding="utf-8-sig"))
        if isinstance(data, dict):
            raw_items = data.get("sources") if isinstance(data.get("sources"), list) else (
                data.get("items") if isinstance(data.get("items"), list) else (
                    data.get("papers") if isinstance(data.get("papers"), list) else None
                )
            )
            if raw_items is None:
                raise ValueError(f"--extra-sources file '{p}' must be a JSON list or {{'sources'|'items'|'papers': [...]}}.")
        elif isinstance(data, list):
            raw_items = data
        else:
            raise ValueError(f"--extra-sources file '{p}' must contain a JSON list or object.")

        for idx, item in enumerate(raw_items):
            if not isinstance(item, dict):
                raise ValueError(f"--extra-sources '{p}'[{idx}] must be a JSON object.")
            title = str(item.get("title") or "").strip()
            if not title:
                raise ValueError(f"--extra-sources '{p}'[{idx}] is missing a non-empty 'title'.")
            st = _norm_source_type(item.get("source_type"), default="other", strict=True)
            emergent_basins = _dedup_ci(_as_str_list(item.get("emergent_basins")) + _as_str_list(item.get("basin")))
            axes = _as_str_list(item.get("matched_axes")) or _as_str_list(item.get("axis"))
            if not axes:
                axes = ["probe:grey_lit"] if emergent_basins else ["general"]
            concepts = _as_str_list(item.get("matched_concepts")) or _as_str_list(item.get("concept_primitive"))
            assumptions = _as_str_list(item.get("matched_assumptions")) or _as_str_list(item.get("target_assumption"))
            authors = _as_str_list(item.get("authors")) or _as_str_list(item.get("author"))
            venue = str(item.get("venue") or item.get("site") or item.get("org") or "").strip()
            abstract = str(item.get("abstract") or item.get("summary") or item.get("notes") or "").strip()
            srcs = _as_str_list(item.get("sources")) or ["web_grey_lit"]
            loaded.append({
                "title": title,
                "source_type": st,
                "year": item.get("year"),
                "published_date": item.get("published_date") or item.get("date"),
                "authors": authors,
                "venue": venue,
                "arxiv_id": item.get("arxiv_id"),
                "doi": item.get("doi"),
                "openalex_id": item.get("openalex_id"),
                "url": item.get("url"),
                "cited_by_count": item.get("cited_by_count"),
                "abstract": abstract,
                "sources": srcs,
                "matched_axes": axes,
                "matched_queries": _as_str_list(item.get("matched_queries")) or _as_str_list(item.get("query")),
                "matched_concepts": concepts,
                "matched_assumptions": assumptions,
                "emergent_basins": emergent_basins,
                "paradigm_era": _norm_paradigm_era(item.get("paradigm_era") if item.get("paradigm_era") is not None else item.get("era")),
                "full_text_read": _parse_bool(item.get("full_text_read", False)),
                "is_critical_or_negative": _parse_bool(item.get("is_critical_or_negative", False)),
            })
    return loaded


def _parse_cats_override(raw: Any) -> Optional[List[str]]:
    if raw is None:
        return None
    if isinstance(raw, list):
        out: List[str] = []
        for item in raw:
            if not isinstance(item, str) or not item.strip():
                raise ValueError(f"Invalid per-query arxiv_cats element: {item!r}; expected non-empty strings.")
            out.append(item.strip())
        return out
    if isinstance(raw, str):
        return [c.strip() for c in raw.split(",") if c.strip()]
    raise ValueError(f"Invalid per-query arxiv_cats value: {raw!r}; expected list of strings or comma-separated string.")


def _parse_axis_str(raw: Any, default: str = "general") -> str:
    if raw is None:
        return default
    if not isinstance(raw, str):
        raise ValueError(f"Query axis/basin must be a string, got {type(raw).__name__}.")
    return raw.strip() or default


def _parse_optional_meta(item: Dict[str, Any], field: str) -> Optional[str]:
    val = item.get(field)
    if val is None:
        return None
    if not isinstance(val, str):
        raise ValueError(f"Query field '{field}' must be a string, got {type(val).__name__}.")
    s = re.sub(r"\s+", " ", val.strip())
    return s or None


def _parse_since_year_override(item: Dict[str, Any]) -> Tuple[bool, Optional[int]]:
    if "since_year" not in item:
        return False, None
    raw = item.get("since_year")
    if raw is None:
        return True, None
    yr = _safe_int(raw)
    if yr is None or not (1900 <= yr <= 2100):
        raise ValueError(f"Invalid per-query since_year={raw!r}; expected null or year between 1900 and 2100.")
    return True, yr


def resolve_query_since_year(
    axis: str,
    global_since_year: Optional[int],
    override_set: bool = False,
    override_val: Optional[int] = None,
) -> Optional[int]:
    if override_set:
        return override_val
    if TRAJECTORY_AXIS_RE.search(_strip_snowball_suffix(axis)):
        return None
    return global_since_year


def _parse_query_entries(
    raw_queries: List[str],
    queries_file: Optional[str],
) -> List[Dict[str, Any]]:
    entries: List[Dict[str, Any]] = []
    qlist = list(raw_queries)

    if queries_file:
        qf_path = Path(queries_file)
        if not qf_path.exists():
            raise ValueError(f"queries file not found: {qf_path}")
        data = json.loads(qf_path.read_text(encoding="utf-8-sig"))
        if isinstance(data, dict) and isinstance(data.get("queries"), list):
            data = data["queries"]

        if isinstance(data, list):
            for idx, item in enumerate(data, start=1):
                if isinstance(item, dict):
                    q_val = item.get("query")
                    if not isinstance(q_val, str) or not q_val.strip():
                        raise ValueError(f"queries[{idx - 1}].query must be a non-empty string.")
                    raw_ax = item.get("axis") if "axis" in item else item.get("basin")
                    ax = _parse_axis_str(raw_ax, default="general")
                    cats = _parse_cats_override(item.get("arxiv_cats")) if "arxiv_cats" in item else None
                    sy_set, sy_val = _parse_since_year_override(item)
                    entries.append({
                        "axis": ax,
                        "query": q_val.strip(),
                        "arxiv_cats": cats,
                        "since_year_set": sy_set,
                        "since_year": sy_val,
                        "concept_primitive": _parse_optional_meta(item, "concept_primitive"),
                        "target_assumption": _parse_optional_meta(item, "target_assumption"),
                    })
                elif isinstance(item, str) and item.strip():
                    qlist.append(item.strip())
                else:
                    raise ValueError(f"queries[{idx - 1}] must be a non-empty string or {{axis, query}} object.")
        elif isinstance(data, dict):
            for k, v in data.items():
                ax_key = str(k).strip() or "general"
                if isinstance(v, list):
                    for q in v:
                        if isinstance(q, dict):
                            q_val = q.get("query")
                            if not isinstance(q_val, str) or not q_val.strip():
                                raise ValueError(f"queries['{ax_key}'] contains object with invalid 'query': {q!r}")
                            sub_ax = _parse_axis_str(q.get("axis"), default=ax_key) if "axis" in q else ax_key
                            cats = _parse_cats_override(q.get("arxiv_cats")) if "arxiv_cats" in q else None
                            sy_set, sy_val = _parse_since_year_override(q)
                            entries.append({
                                "axis": sub_ax,
                                "query": q_val.strip(),
                                "arxiv_cats": cats,
                                "since_year_set": sy_set,
                                "since_year": sy_val,
                                "concept_primitive": _parse_optional_meta(q, "concept_primitive"),
                                "target_assumption": _parse_optional_meta(q, "target_assumption"),
                            })
                        elif isinstance(q, str) and q.strip():
                            entries.append({
                                "axis": ax_key,
                                "query": q.strip(),
                                "arxiv_cats": None,
                                "since_year_set": False,
                                "since_year": None,
                                "concept_primitive": None,
                                "target_assumption": None,
                            })
                        else:
                            raise ValueError(f"queries['{ax_key}'] contains non-string or empty entry: {q!r}")
                elif isinstance(v, str) and v.strip():
                    entries.append({
                        "axis": ax_key,
                        "query": v.strip(),
                        "arxiv_cats": None,
                        "since_year_set": False,
                        "since_year": None,
                        "concept_primitive": None,
                        "target_assumption": None,
                    })
                else:
                    raise ValueError(f"queries['{ax_key}'] must be a string or list of query strings/objects.")
        else:
            raise ValueError("queries file must be a JSON list or object.")

    for rq in qlist:
        if "::" in rq:
            ax, q = rq.split("::", 1)
            q_clean = q.strip()
            if not q_clean:
                raise ValueError(f"Empty search query after '::' in '{rq}'.")
            entries.append({
                "axis": ax.strip() or "general",
                "query": q_clean,
                "arxiv_cats": None,
                "since_year_set": False,
                "since_year": None,
                "concept_primitive": None,
                "target_assumption": None,
            })
        else:
            q_clean = rq.strip()
            if not q_clean:
                raise ValueError("Empty --query string provided.")
            entries.append({
                "axis": "general",
                "query": q_clean,
                "arxiv_cats": None,
                "since_year_set": False,
                "since_year": None,
                "concept_primitive": None,
                "target_assumption": None,
            })

    deduped: List[Dict[str, Any]] = []
    seen_pairs: Set[Tuple[Any, ...]] = set()
    for ent in entries:
        cats_key = tuple(ent["arxiv_cats"]) if ent["arxiv_cats"] is not None else None
        key = (
            ent["axis"].lower(),
            re.sub(r"\s+", " ", ent["query"].lower()),
            cats_key,
            bool(ent.get("since_year_set", False)),
            ent.get("since_year"),
        )
        if key not in seen_pairs:
            seen_pairs.add(key)
            deduped.append(ent)
    return deduped


def _parse_query_specs(
    raw_queries: List[str],
    queries_file: Optional[str],
) -> List[Tuple[str, str, Optional[List[str]]]]:
    """Backwards-compatible tuple view of _parse_query_entries."""
    return [(e["axis"], e["query"], e["arxiv_cats"]) for e in _parse_query_entries(raw_queries, queries_file)]


def resolve_query_arxiv_cats(axis: str, global_cats: List[str], override_cats: Optional[List[str]]) -> List[str]:
    if override_cats is not None:
        return override_cats
    if _should_bypass_global_arxiv_cats(axis):
        return []
    return list(global_cats)


def main() -> int:
    parser = argparse.ArgumentParser(description="Multi-axis literature & grey-lit harvester and diversity auditor (arXiv + OpenAlex + --extra-sources).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_search = sub.add_parser("search", help="Harvest papers across tagged queries from arXiv and OpenAlex.")
    p_search.add_argument("--query", action="append", default=[], help="Query as 'basin_or_axis::search terms' (repeatable).")
    p_search.add_argument("--queries-file", default=None, help="JSON file of queries ({basin: [q1, q2]} or [{axis, query, concept_primitive?, target_assumption?, arxiv_cats?, since_year?}]).")
    p_search.add_argument("--sources", default="arxiv,openalex", help="Comma-separated sources: arxiv,openalex (default: both).")
    p_search.add_argument("--arxiv-cats", default="", help="Optional comma-separated arXiv categories (automatically bypassed for bridge:* and *:synonym axes unless overridden per query).")
    p_search.add_argument("--per-query", type=int, default=8, help="Max results per source per query (default: 8).")
    p_search.add_argument("--since-year", type=int, default=None, help="Optional global lower publication year bound (automatically bypassed for *:dead_end / *:historical / probe:trajectory axes or per-query 'since_year': null).")
    p_search.add_argument("--sort", choices=["relevance", "cited", "recent"], default=None, help="Sort priority (default: relevance; scoop_check defaults to recent output ordering unless overridden).")
    p_search.add_argument("--snowball-top", type=int, default=0, help="Snowball backward/forward citations on top-K OpenAlex hits round-robin across basins.")
    p_search.add_argument("--mode", choices=["wide_scan", "emergent_basins", "fast_track", "scoop_check", "basin_jump", "bridge"], default="wide_scan", help="Diversity quota mode.")
    p_search.add_argument("--sleep", type=float, default=0.5, help="Polite delay seconds for OpenAlex (arXiv automatically enforces >=3.0s).")
    p_search.add_argument("--extra-sources", action="append", default=[], help="Optional JSON file(s) of web grey-lit sources (blogs, lab tech reports, OpenReview critiques, public repos) to merge & audit alongside papers.")
    p_search.add_argument("--md-limit", type=int, default=100, help="Max sources to include in Markdown table (default: 100).")
    p_search.add_argument("--output", default=None, help="Path to write full harvested JSON.")
    p_search.add_argument("--markdown-out", default=None, help="Optional path to write compact Markdown triage table.")
    p_search.add_argument("--json", action="store_true", help="Print full JSON report to stdout.")

    p_audit = sub.add_parser("audit-corpus", help="Audit an existing harvested JSON corpus offline against diversity quotas (optionally merging --extra-sources).")
    p_audit.add_argument("--input", required=True, help="Path to harvested JSON file.")
    p_audit.add_argument("--extra-sources", action="append", default=[], help="Optional JSON file(s) of grey-lit blogs/reports/OpenReview/repos to merge before auditing.")
    p_audit.add_argument("--mode", choices=["wide_scan", "emergent_basins", "fast_track", "scoop_check", "basin_jump", "bridge"], default="wide_scan")
    p_audit.add_argument("--sort", choices=["relevance", "cited", "recent"], default=None, help="Output sort priority (default: recent for scoop_check, relevance otherwise).")
    p_audit.add_argument("--output", default=None, help="Optional path to write merged JSON.")
    p_audit.add_argument("--markdown-out", default=None, help="Optional path to write merged Markdown summary.")
    p_audit.add_argument("--md-limit", type=int, default=100, help="Max sources in Markdown output (default: 100).")
    p_audit.add_argument("--strict", action="store_true", help="Exit with code 1 if any diversity warning is raised.")
    p_audit.add_argument("--json", action="store_true", help="Emit audit JSON to stdout.")

    args = parser.parse_args()

    if args.cmd == "audit-corpus":
        in_path = Path(args.input)
        if not in_path.exists():
            print(f"ERROR: file not found: {in_path}", file=sys.stderr)
            return 2
        try:
            data = json.loads(in_path.read_text(encoding="utf-8-sig"))
        except (json.JSONDecodeError, OSError, UnicodeDecodeError) as exc:
            print(f"ERROR: failed to read/parse {in_path}: {exc}", file=sys.stderr)
            return 2
        raw_list = data["papers"] if isinstance(data, dict) and isinstance(data.get("papers"), list) else (data if isinstance(data, list) else None)
        if raw_list is None:
            print("ERROR: expected JSON list of papers or {'papers': [...]}", file=sys.stderr)
            return 2
        combined = list(raw_list)
        if args.extra_sources:
            try:
                combined.extend(_load_extra_sources(args.extra_sources))
            except (ValueError, json.JSONDecodeError, OSError, UnicodeDecodeError) as exc:
                print(f"ERROR: {exc}", file=sys.stderr)
                return 2
        audit_sort = args.sort if args.sort is not None else ("recent" if args.mode == "scoop_check" else "relevance")
        merged = merge_and_deduplicate(combined, sort_mode=audit_sort)
        rep = audit_corpus_diversity(merged, mode=args.mode)
        if args.output:
            out_bundle = {
                "diversity_report": rep,
                "fetch_errors": data.get("fetch_errors", []) if isinstance(data, dict) else [],
                "queries_executed": data.get("queries_executed", []) if isinstance(data, dict) else [],
                "papers": merged,
            }
            out_p = Path(args.output)
            out_p.parent.mkdir(parents=True, exist_ok=True)
            out_p.write_text(json.dumps(out_bundle, indent=2) + "\n", encoding="utf-8")
        if args.markdown_out:
            md_p = Path(args.markdown_out)
            md_p.parent.mkdir(parents=True, exist_ok=True)
            md_p.write_text(render_markdown_table(merged, rep, limit=max(1, args.md_limit)), encoding="utf-8")
        if args.json:
            print(json.dumps(rep, indent=2))
        else:
            eff_noun = "probe(s)" if rep["clustering_stage"] == "unanchored_wide_scan" else ("emergent basin(s)" if rep["clustering_stage"] == "bottom_up_emergent_basins" else "effective basin(s)/axes")
            print(f"Corpus Audit ({args.mode} | {rep['clustering_stage']}): {rep['total_unique_papers']} unique sources (papers={rep['paper_sources']}, grey_lit={rep['non_paper_sources']}) across {rep['distinct_basins']} {eff_noun} | Concept primitives: {rep['concept_primitives_covered']}")
            print(f"Source types: {rep['source_type_counts']} | Time buckets: {rep['time_buckets']} | Era span: {rep['era_span_years']} yrs (trajectory={rep['trajectory_sources']}) | Critical/negative: {rep['critical_or_negative_papers']} | Bridge: {rep['bridge_papers']} | Full-text read: {rep['full_text_read_papers']}")
            print(f"Warnings: {len(rep['warnings'])}")
            for w in rep["warnings"]:
                print(f"  [WARN] {w}")
        return 1 if (args.strict and rep["warnings"]) else 0

    try:
        entries = _parse_query_entries(args.query, args.queries_file)
    except (ValueError, json.JSONDecodeError, OSError, UnicodeDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    if not entries:
        print("ERROR: provide at least one --query or --queries-file.", file=sys.stderr)
        return 2

    sources = {s.strip().lower() for s in args.sources.split(",") if s.strip()}
    invalid_sources = sources - {"arxiv", "openalex"}
    if not sources or invalid_sources:
        print(f"ERROR: invalid --sources '{args.sources}'; allowed values: arxiv, openalex.", file=sys.stderr)
        return 2

    if not math.isfinite(args.sleep) or args.sleep < 0:
        print(f"ERROR: invalid --sleep '{args.sleep}'; expected finite non-negative number.", file=sys.stderr)
        return 2
    if args.since_year is not None and not (1900 <= args.since_year <= 2100):
        print(f"ERROR: invalid --since-year '{args.since_year}'; expected year between 1900 and 2100.", file=sys.stderr)
        return 2

    api_sort = args.sort or "relevance"
    global_arxiv_cats = [c.strip() for c in args.arxiv_cats.split(",") if c.strip()]
    raw_papers: List[Dict[str, Any]] = []
    fetch_errors: List[str] = []
    queries_log: List[Dict[str, Any]] = []

    for ent in entries:
        axis = ent["axis"]
        q = ent["query"]
        concept = ent["concept_primitive"]
        assumption = ent["target_assumption"]
        eff_cats = resolve_query_arxiv_cats(axis, global_arxiv_cats, ent["arxiv_cats"])
        eff_since_year = resolve_query_since_year(axis, args.since_year, ent.get("since_year_set", False), ent.get("since_year"))
        qlog: Dict[str, Any] = {"axis": axis, "query": q, "arxiv_cats": eff_cats, "since_year": eff_since_year}
        if concept:
            qlog["concept_primitive"] = concept
        if assumption:
            qlog["target_assumption"] = assumption
        queries_log.append(qlog)

        fetched_for_q: List[Dict[str, Any]] = []
        if "arxiv" in sources:
            ps, err = query_arxiv(q, axis=axis, max_results=args.per_query, since_year=eff_since_year, sort=api_sort, categories=eff_cats)
            fetched_for_q.extend(ps)
            if err:
                fetch_errors.append(err)
        if "openalex" in sources:
            ps, err = query_openalex(q, axis=axis, max_results=args.per_query, since_year=eff_since_year, sort=api_sort, sleep_sec=args.sleep)
            fetched_for_q.extend(ps)
            if err:
                fetch_errors.append(err)

        for fp in fetched_for_q:
            if concept:
                fp["matched_concepts"] = [concept]
            if assumption:
                fp["matched_assumptions"] = [assumption]
        raw_papers.extend(fetched_for_q)

    if args.snowball_top > 0:
        if "openalex" in sources:
            sb_papers, sb_errs = snowball_openalex(raw_papers, top_k=args.snowball_top, sleep_sec=args.sleep)
            raw_papers.extend(sb_papers)
            fetch_errors.extend(sb_errs)
        else:
            fetch_errors.append("Warning: --snowball-top requires 'openalex' in --sources; snowballing skipped.")

    api_fetched_count = len(raw_papers)

    if args.extra_sources:
        try:
            raw_papers.extend(_load_extra_sources(args.extra_sources))
        except (ValueError, json.JSONDecodeError, OSError, UnicodeDecodeError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2

    effective_sort = args.sort if args.sort is not None else ("recent" if args.mode == "scoop_check" else "relevance")
    merged = merge_and_deduplicate(raw_papers, sort_mode=effective_sort)
    report = audit_corpus_diversity(merged, mode=args.mode)
    bundle = {
        "diversity_report": report,
        "fetch_errors": fetch_errors,
        "queries_executed": queries_log,
        "papers": merged,
    }

    if args.output:
        out_p = Path(args.output)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(bundle, indent=2) + "\n", encoding="utf-8")

    if args.markdown_out:
        md_p = Path(args.markdown_out)
        md_p.parent.mkdir(parents=True, exist_ok=True)
        md_p.write_text(render_markdown_table(merged, report, limit=max(1, args.md_limit)), encoding="utf-8")

    if args.json:
        print(json.dumps(bundle, indent=2))
    else:
        eff_noun = "probe(s)" if report["clustering_stage"] == "unanchored_wide_scan" else ("emergent basin(s)" if report["clustering_stage"] == "bottom_up_emergent_basins" else "effective basin(s)/axes")
        print(f"Harvested {report['total_unique_papers']} unique sources (papers={report['paper_sources']}, grey_lit={report['non_paper_sources']}, {args.mode} | {report['clustering_stage']}) across {report['distinct_basins']} {eff_noun} (concepts={report['concept_primitives_covered']}, bridge={report['bridge_papers']}).")
        print(f"Sources: {report['source_counts']} | Time buckets: {report['time_buckets']} | Era span: {report['era_span_years']} yrs (trajectory={report['trajectory_sources']}) | Critical/negative: {report['critical_or_negative_papers']}")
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

    return 0 if (api_fetched_count > 0 or not fetch_errors) else 1


if __name__ == "__main__":
    sys.exit(main())
