#!/usr/bin/env python3
"""Deterministic LaTeX manuscript grounding & integrity auditor.

Checks a .tex file (plus optional .bib and figures directory) for documented
LLM writing failure modes:
1. Undefined citation keys not present in .bib (or inline filecontents).
2. Citation placeholders such as [?] or (?).
3. Missing or duplicated \\includegraphics figure files.
4. Duplicate \\section headers and mismatched \\begin{env}/\\end{env} blocks.
5. Leftover draft placeholders (TODO, TBD, FIXME, XX, ??).
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

IMAGE_EXTENSIONS = (".png", ".pdf", ".jpg", ".jpeg", ".eps", ".svg")


def _strip_comments(tex: str) -> str:
    lines = []
    for line in tex.splitlines():
        # Strip unescaped % comments (preserving \% while stripping after \\%)
        cleaned = re.sub(r"((?<!\\)(?:\\\\)*)%.*$", r"\1", line)
        lines.append(cleaned)
    return "\n".join(lines)


def _extract_bib_keys(bib_text: str) -> Set[str]:
    keys: Set[str] = set()
    for entry_type, key in re.findall(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", bib_text):
        if entry_type.lower() not in {"string", "preamble", "comment"}:
            keys.add(key)
    return keys


def _resolve_figure(fig_ref: str, search_dirs: List[Path]) -> bool:
    ref = fig_ref.strip()
    if not ref:
        return False
    for d in search_dirs:
        direct = d / ref
        if direct.exists():
            return True
        if not Path(ref).suffix:
            for ext in IMAGE_EXTENSIONS:
                if (d / (ref + ext)).exists():
                    return True
    return False


def audit_latex(
    tex_path: Path,
    bib_path: Optional[Path] = None,
    fig_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []

    raw_tex = tex_path.read_text(encoding="utf-8-sig")
    tex = _strip_comments(raw_tex)

    # Extract inline filecontents .bib blocks before stripping verbatim-like environments
    inline_bibs = re.findall(
        r"\\begin\{filecontents\*?\}\{[^}]*\.bib\}(.*?)\\end\{filecontents\*?\}",
        raw_tex,
        re.DOTALL,
    )

    # Strip matched verbatim/code/filecontents environments to prevent false positives
    tex_body = re.sub(
        r"\\begin\{(verbatim|lstlisting|minted|filecontents\*?)\}.*?\\end\{\1\}",
        "",
        tex,
        flags=re.DOTALL,
    )

    # 1. Extract citations & check against bib
    cite_blocks = re.findall(
        r"\\(?:(?:text|paren|auto|foot|super|full|no|smart)?cite[a-zA-Z*]*)\s*(?:\[[^\]]*\]\s*)*\{([^}]*)\}",
        tex_body,
    )
    cited_keys: List[str] = []
    for block in cite_blocks:
        for key in block.split(","):
            k = key.strip()
            if k and k != "*":
                cited_keys.append(k)

    bib_keys: Set[str] = set()
    bib_checked = False
    if bib_path is not None:
        if not bib_path.exists():
            errors.append(f"BibTeX file not found: {bib_path}")
        else:
            bib_keys.update(_extract_bib_keys(bib_path.read_text(encoding="utf-8-sig")))
            bib_checked = True

    for ib in inline_bibs:
        bib_keys.update(_extract_bib_keys(ib))
        bib_checked = True

    if cited_keys and bib_checked:
        missing_cites = sorted(set(cited_keys) - bib_keys)
        for mc in missing_cites:
            errors.append(f"Undefined citation key '\\cite{{{mc}}}' not found in BibTeX.")
    elif cited_keys and not bib_checked:
        warnings.append(
            f"Found {len(set(cited_keys))} unique citation keys, but no --bib file or inline .bib was supplied to verify them."
        )

    # Check for unresolved ? citation placeholders
    if re.search(r"(\[\s*\?\s*\]|\(\s*\?\s*\)|\?\?)", tex_body):
        errors.append("Found unresolved citation/reference placeholder ('[?]', '(?)', or '??') in LaTeX.")

    # 2. Figures check
    fig_refs = re.findall(r"\\includegraphics\s*(?:\[[^\]]*\]\s*)?\{([^}]*)\}", tex_body)
    fig_counts = Counter(f.strip() for f in fig_refs if f.strip())
    for fig, cnt in fig_counts.items():
        if cnt > 1:
            warnings.append(f"Figure '{fig}' is included {cnt} times via \\includegraphics.")

    search_dirs: List[Path] = []
    if fig_dir is not None:
        if not fig_dir.exists():
            errors.append(f"Figures directory not found: {fig_dir}")
        else:
            search_dirs.append(fig_dir)
    search_dirs.append(tex_path.parent)

    for fig in sorted(fig_counts.keys()):
        if not _resolve_figure(fig, search_dirs):
            errors.append(f"Missing figure file referenced by \\includegraphics: '{fig}'.")

    # 3. Duplicate top-level sections
    sections = [s.strip() for s in re.findall(r"\\section\*?\{([^}]*)\}", tex_body)]
    for sec, cnt in Counter(sections).items():
        if cnt > 1:
            errors.append(f"Duplicate \\section{{{sec}}} header found ({cnt} occurrences).")

    # 4. Balanced \begin{env} / \end{env} (unclosed verbatim/filecontents remain visible here)
    begins = Counter(re.findall(r"\\begin\{([^}]+)\}", tex_body))
    ends = Counter(re.findall(r"\\end\{([^}]+)\}", tex_body))
    for env in sorted(set(begins.keys()) | set(ends.keys())):
        if begins[env] != ends[env]:
            errors.append(
                f"Mismatched LaTeX environment '{env}': {begins[env]} \\begin vs. {ends[env]} \\end."
            )

    # Catch accidental HTML closing tags (documented in Sakana v1)
    if re.search(r"</\s*end\b", tex_body, re.I):
        errors.append("Found accidental HTML-style '</end' tag in LaTeX.")

    # 5. Leftover placeholders
    for pat, label in [(r"\bTODO\b", "TODO"), (r"\bTBD\b", "TBD"), (r"\bFIXME\b", "FIXME"), (r"\bXX+\b", "XX")]:
        hits = re.findall(pat, tex_body)
        if hits:
            warnings.append(f"Found {len(hits)} leftover draft placeholder(s): '{label}'.")

    return {
        "file": str(tex_path),
        "unique_citations": len(set(cited_keys)),
        "figures_referenced": len(fig_counts),
        "sections": len(sections),
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit LaTeX manuscript citations, figures, and integrity.")
    parser.add_argument("--tex", required=True, help="Path to main .tex manuscript file.")
    parser.add_argument("--bib", default=None, help="Optional path to .bib file.")
    parser.add_argument("--fig-dir", default=None, help="Optional directory containing figure files.")
    parser.add_argument("--json", action="store_true", help="Output report as JSON.")
    args = parser.parse_args()

    tex_path = Path(args.tex)
    if not tex_path.exists():
        print(f"ERROR: .tex file not found: {tex_path}", file=sys.stderr)
        return 2

    bib_path = Path(args.bib) if args.bib else None
    fig_dir = Path(args.fig_dir) if args.fig_dir else None
    report = audit_latex(tex_path, bib_path=bib_path, fig_dir=fig_dir)

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"LaTeX Audit: {tex_path}")
        print(
            f"Citations: {report['unique_citations']} unique | "
            f"Figures: {report['figures_referenced']} | Sections: {report['sections']}"
        )
        print(f"Errors: {len(report['errors'])} | Warnings: {len(report['warnings'])}")
        for e in report["errors"]:
            print(f"  [ERROR] {e}")
        for w in report["warnings"]:
            print(f"  [WARN]  {w}")

    return 1 if report["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
