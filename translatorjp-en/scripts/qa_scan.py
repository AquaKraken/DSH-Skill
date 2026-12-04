#!/usr/bin/env python3
"""Generic multi-check QA audit scanner for JP-to-EN CSV localization in DSH.

Zero hardcoded character names or project terms.
Reads optional _tl_work/glossary.json dynamically to enforce project canon.
"""

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HAS_JP = re.compile(r"[\u3040-\u309F\u30A0-\u30FF\u4E00-\u9FFF\uFF66-\uFF9F]")
TAG_ONLY = re.compile(r"^(?:\s|\[[^\[\]]*\]|\{[^{}]*\}|<[^>]*>|\\[A-Za-z0-9\[\]]+|%[sdif]|[0-9.,:;!?/\\\-_+=*#@~|()])+$")
INLINE_TAGS = re.compile(r"\[[^\[\]]+\]|\\[A-Za-z]\[\d+\]|\{[^{}]+\}|%[sdif]")
HEARTS_AND_EMOJI = re.compile(r"[\u2665\u2661\u2764\u266A\u266B\u2600-\u27BF\U0001F300-\U0001FAFF]")
UNICODE_ESCAPE = re.compile(r"\\u[0-9a-fA-F]{4}")
REFUSAL_RE = re.compile(
    r"\b(?:as an AI|I cannot (?:continue|help|assist|provide|translate|fulfill)|"
    r"inappropriate content|explicit content|censored|redacted|\[cut|Note:|TL:|Translation:)\b",
    re.IGNORECASE,
)
ASTERISK_CENSOR_RE = re.compile(r"\b[A-Za-z]+\*+[A-Za-z]*\b")
EUPHEMISM_RE = re.compile(
    r"\b(?:private parts|intimate area|down there|self-pleasure|throbbing member|"
    r"womanly core|nether regions|mammary glands|prime specimen)\b",
    re.IGNORECASE,
)
AI_SLOP_RE = re.compile(
    r"\b(?:a hint of|a trace of|a wave of|a flicker of|couldn't help but|"
    r"let out a breath|sent shivers down|testament to|tapestry of|ministrations)\b",
    re.IGNORECASE,
)


def detect_encoding(path: Path) -> str:
    raw = path.read_bytes()
    return "utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8"


def is_header_row(row: list[str]) -> bool:
    return bool(row) and row[0].strip().lower() == "original text"


def is_translatable(text: str) -> bool:
    return bool(text and text.strip() and HAS_JP.search(text) and not TAG_ONLY.match(text))


def load_glossary(glossary_path: Path | None) -> dict[str, str]:
    if not glossary_path or not glossary_path.exists():
        return {}
    data = json.loads(glossary_path.read_text(encoding="utf-8"))
    terms: dict[str, str] = {}
    for section in ("characters", "terms", "laughs_and_tics"):
        block = data.get(section)
        if isinstance(block, dict):
            for jp, val in block.items():
                if not jp or jp.startswith("<"):
                    continue
                canonical = str(val).split("|")[0].strip()
                if canonical and not canonical.startswith("<"):
                    terms[jp] = canonical
    return terms


def main() -> int:
    parser = argparse.ArgumentParser(description="Multi-check JP-EN CSV QA scanner (no hardcoded canon).")
    parser.add_argument("--data", required=True, help="Root folder containing .csv files")
    parser.add_argument("--col", type=int, default=4, help="0-based target translation column (default: 4)")
    parser.add_argument("--glossary", help="Optional path to dynamic project glossary.json")
    parser.add_argument("--out", help="Optional path to save full JSON flag report")
    parser.add_argument("--mt-cols", default="1,2,3", help="Comma-separated MT reference column indices (default: 1,2,3)")
    args = parser.parse_args()

    data_dir = Path(args.data)
    mt_cols = [int(x) for x in args.mt_cols.split(",") if x.strip().isdigit()]
    glossary = load_glossary(Path(args.glossary) if args.glossary else None)

    flags: list[dict] = []
    counts = Counter()
    dup_map: dict[str, list[tuple[str, int, str]]] = defaultdict(list)
    total_files = 0
    total_jp = 0

    for p in sorted(data_dir.rglob("*.csv")):
        total_files += 1
        rel = p.relative_to(data_dir).as_posix()
        enc = detect_encoding(p)
        try:
            with p.open("r", encoding=enc, newline="") as f:
                rows = list(csv.reader(f))
        except Exception as exc:
            flags.append({"cat": "parse_error", "file": rel, "row": -1, "detail": str(exc)})
            counts["parse_error"] += 1
            continue

        for idx, row in enumerate(rows):
            if idx == 0 and is_header_row(row):
                continue
            jp = row[0] if row else ""
            if not is_translatable(jp):
                continue
            total_jp += 1
            en = row[args.col] if len(row) > args.col else ""

            # 1. Empty cell
            if not en.strip():
                flags.append({"cat": "empty", "file": rel, "row": idx, "jp": jp, "en": en})
                counts["empty"] += 1
                continue

            dup_map[jp].append((rel, idx, en))

            # 2. Residual JP (skip font-stack style config strings)
            if HAS_JP.search(en) and "font" not in rel.lower() and "config" not in rel.lower():
                flags.append({"cat": "leftover_jp", "file": rel, "row": idx, "jp": jp, "en": en})
                counts["leftover_jp"] += 1

            # 3. Literal \uXXXX escape leak
            if UNICODE_ESCAPE.search(en):
                flags.append({"cat": "unicode_escape", "file": rel, "row": idx, "jp": jp, "en": en})
                counts["unicode_escape"] += 1

            # 4. Inline tags preservation
            jp_tags = Counter(INLINE_TAGS.findall(jp))
            en_tags = Counter(INLINE_TAGS.findall(en))
            if jp_tags != en_tags:
                flags.append({"cat": "tag_mismatch", "file": rel, "row": idx, "jp": jp, "en": en, "detail": f"jp={dict(jp_tags)} en={dict(en_tags)}"})
                counts["tag_mismatch"] += 1

            # 5. Emoji & heart count preservation
            jp_em = len(HEARTS_AND_EMOJI.findall(jp))
            en_em = len(HEARTS_AND_EMOJI.findall(en))
            if jp_em != en_em:
                flags.append({"cat": "emoji_mismatch", "file": rel, "row": idx, "jp": jp, "en": en, "detail": f"jp={jp_em} en={en_em}"})
                counts["emoji_mismatch"] += 1

            # 6. Embedded newline / tab preservation
            if jp.count("\n") != en.count("\n") or jp.count("\t") != en.count("\t"):
                flags.append({"cat": "whitespace_mismatch", "file": rel, "row": idx, "jp": jp, "en": en, "detail": f"nl:{jp.count(chr(10))}->{en.count(chr(10))} tab:{jp.count(chr(9))}->{en.count(chr(9))}"})
                counts["whitespace_mismatch"] += 1

            # 7. Censorship / refusal / asterisk / softening
            if REFUSAL_RE.search(en) or ASTERISK_CENSOR_RE.search(en) or EUPHEMISM_RE.search(en):
                flags.append({"cat": "censorship_or_softening", "file": rel, "row": idx, "jp": jp, "en": en})
                counts["censorship_or_softening"] += 1

            # 8. AI prose slop check (only on longer lines)
            if len(en) >= 35 and AI_SLOP_RE.search(en):
                flags.append({"cat": "ai_slop", "file": rel, "row": idx, "jp": jp, "en": en})
                counts["ai_slop"] += 1

            # 9. Verbatim MT copy on long prose lines (>= 24 chars)
            if len(en.strip()) >= 24:
                for mc in mt_cols:
                    if mc != args.col and mc < len(row) and row[mc].strip() == en.strip():
                        flags.append({"cat": "mt_verbatim_long", "file": rel, "row": idx, "jp": jp, "en": en, "detail": f"matches col {mc}"})
                        counts["mt_verbatim_long"] += 1
                        break

            # 10. Dynamic glossary enforcement (respecting longer compounds when exact term appears)
            for g_jp, g_en in glossary.items():
                if g_jp in jp and g_en.lower() not in en.lower():
                    flags.append({"cat": "glossary_drift", "file": rel, "row": idx, "jp": jp, "en": en, "detail": f"expected '{g_en}' for '{g_jp}'"})
                    counts["glossary_drift"] += 1

    # 11. Duplicate JP line consistency check across files
    for jp, occs in dup_map.items():
        distinct = {en for _, _, en in occs}
        if len(distinct) > 1:
            sample_locs = [f"{f}:{r}" for f, r, _ in occs[:4]]
            flags.append({"cat": "duplicate_drift", "file": sample_locs[0], "row": occs[0][1], "jp": jp, "detail": f"{len(distinct)} variants across {sample_locs}: {list(distinct)[:3]}"})
            counts["duplicate_drift"] += 1

    report = {
        "files_scanned": total_files,
        "translatable_rows": total_jp,
        "glossary_terms_loaded": len(glossary),
        "total_flags": len(flags),
        "counts_by_category": dict(counts),
        "flags": flags,
    }

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    summary = {k: v for k, v in report.items() if k != "flags"}
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
