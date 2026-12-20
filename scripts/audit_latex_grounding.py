#!/usr/bin/env python3
"""Deterministic LaTeX manuscript grounding & submission-readiness auditor.

Checks a .tex file (plus optional .bib and figures directory) for:
1. Undefined citation keys not present in .bib (or inline filecontents).
2. Unresolved citation/reference placeholders ([?], (?), ??).
3. Missing or duplicated \\includegraphics figure files.
4. Duplicate \\section headers and mismatched \\begin{env}/\\end{env} blocks.
5. Accidental HTML </end tags and leftover draft placeholders (TODO, TBD, FIXME, XX).
6. Track-calibrated readiness (--track main_spotlight_oral|workshop_oral):
   - Limitations / Reproducibility / Broader Impact section check (main_spotlight_oral).
   - Uncertainty reporting check (\\pm / CI / std) when quantitative tabular results exist.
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
    track: str = "main_spotlight_oral",
) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []

    raw_tex = tex_path.read_text(encoding="utf-8-sig")
    tex = _strip_comments(raw_tex)

    inline_bibs = re.findall(
        r"\\begin\{filecontents\*?\}\{[^}]*\.bib\}(.*?)\\end\{filecontents\*?\}",
        raw_tex,
        re.DOTALL,
    )

    tex_body = re.sub(
        r"\\begin\{(verbatim|lstlisting|minted|filecontents\*?)\}.*?\\end\{\1\}",
        "",
        tex,
        flags=re.DOTALL,
    )

    # 1. Citations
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

    if re.search(r"(\[\s*\?\s*\]|\(\s*\?\s*\)|\?\?)", tex_body):
        errors.append("Found unresolved citation/reference placeholder ('[?]', '(?)', or '??') in LaTeX.")

    # 2. Figures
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

    # 3. Sections & Limitations check
    sections = [s.strip() for s in re.findall(r"\\section\*?\{([^}]*)\}", tex_body)]
    all_headings = [s.strip() for s in re.findall(r"\\(?:sub)*section\*?\{([^}]*)\}", tex_body)]
    for sec, cnt in Counter(sections).items():
        if cnt > 1:
            errors.append(f"Duplicate \\section{{{sec}}} header found ({cnt} occurrences).")

    has_limitations = any(
        re.search(r"\b(limitation|reproduc|broader impact|ethic|failure boundar)", h, re.I)
        for h in all_headings
    )
    if track == "main_spotlight_oral" and sections and not has_limitations:
        warnings.append(
            "Main-track draft has no explicit Limitations / Failure Boundaries / Reproducibility section (expected by NeurIPS/ICLR/ICML checklists)."
        )

    # 4. Balanced environments & HTML tags
    begins = Counter(re.findall(r"\\begin\{([^}]+)\}", tex_body))
    ends = Counter(re.findall(r"\\end\{([^}]+)\}", tex_body))
    for env in sorted(set(begins.keys()) | set(ends.keys())):
        if begins[env] != ends[env]:
            errors.append(
                f"Mismatched LaTeX environment '{env}': {begins[env]} \\begin vs. {ends[env]} \\end."
            )

    if re.search(r"</\s*end\b", tex_body, re.I):
        errors.append("Found accidental HTML-style '</end' tag in LaTeX.")

    # 5. Quantitative tables without uncertainty indicators
    tabular_blocks = re.findall(r"\\begin\{tabular\}.*?\\end\{tabular\}", tex_body, flags=re.DOTALL)
    numeric_tables_without_uncertainty = 0
    for tb in tabular_blocks:
        if re.search(r"\d+\.\d+", tb) and not re.search(r"\\pm|±|\bstd\b|\bCI\b|\bSE\b|\+-", tb, re.I):
            numeric_tables_without_uncertainty += 1
    if numeric_tables_without_uncertainty > 0:
        warnings.append(
            f"Found {numeric_tables_without_uncertainty} numeric tabular block(s) without uncertainty markers (\\pm, CI, std, SE); verify multi-seed error bars."
        )

    # 6. Leftover draft placeholders
    for pat, label in [(r"\bTODO\b", "TODO"), (r"\bTBD\b", "TBD"), (r"\bFIXME\b", "FIXME"), (r"\bXX+\b", "XX")]:
        hits = re.findall(pat, tex_body)
        if hits:
            warnings.append(f"Found {len(hits)} leftover draft placeholder(s): '{label}'.")

    return {
        "file": str(tex_path),
        "track": track,
        "unique_citations": len(set(cited_keys)),
        "figures_referenced": len(fig_counts),
        "sections": len(sections),
        "has_limitations_section": has_limitations,
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit LaTeX manuscript citations, figures, uncertainty, and integrity.")
    parser.add_argument("--tex", required=True, help="Path to main .tex manuscript file.")
    parser.add_argument("--bib", default=None, help="Optional path to .bib file.")
    parser.add_argument("--fig-dir", default=None, help="Optional directory containing figure files.")
    parser.add_argument(
        "--track",
        choices=["main_spotlight_oral", "workshop_oral"],
        default="main_spotlight_oral",
        help="Submission track for readiness checks (default: main_spotlight_oral).",
    )
    parser.add_argument("--json", action="store_true", help="Output report as JSON.")
    args = parser.parse_args()

    tex_path = Path(args.tex)
    if not tex_path.exists():
        print(f"ERROR: .tex file not found: {tex_path}", file=sys.stderr)
        return 2

    bib_path = Path(args.bib) if args.bib else None
    fig_dir = Path(args.fig_dir) if args.fig_dir else None
    report = audit_latex(tex_path, bib_path=bib_path, fig_dir=fig_dir, track=args.track)

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"LaTeX Audit ({args.track}): {tex_path}")
        print(
            f"Citations: {report['unique_citations']} unique | "
            f"Figures: {report['figures_referenced']} | Sections: {report['sections']} | "
            f"Limitations section: {report['has_limitations_section']}"
        )
        print(f"Errors: {len(report['errors'])} | Warnings: {len(report['warnings'])}")
        for e in report["errors"]:
            print(f"  [ERROR] {e}")
        for w in report["warnings"]:
            print(f"  [WARN]  {w}")

    return 1 if report["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
