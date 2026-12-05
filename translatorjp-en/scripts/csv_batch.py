#!/usr/bin/env python3
"""Generic RFC-4180 CSV batch localization helper for DeepSeek Harness (dsh).

Zero hardcoded character names, paths, or column layouts.
Subcommands: probe, status, copy-non-jp, next, apply, add-col, read-chunk.
"""

import argparse
import csv
import json
import re
import sys
from pathlib import Path

HAS_JP = re.compile(r"[\u3040-\u309F\u30A0-\u30FF\u4E00-\u9FFF\uFF66-\uFF9F]")
TAG_ONLY = re.compile(r"^(?:\s|\[[^\[\]]*\]|\{[^{}]*\}|<[^>]*>|\\[A-Za-z0-9\[\]]+|%[sdif]|[0-9.,:;!?/\\\-_+=*#@~|()])+$")


def detect_file_meta(path: Path) -> tuple[str, str]:
    raw = path.read_bytes()
    encoding = "utf-8-sig" if raw.startswith(b"\xef\xbb\xbf") else "utf-8"
    newline_seq = "\r\n" if b"\r\n" in raw else "\n"
    return encoding, newline_seq


def is_header_row(row: list[str]) -> bool:
    return bool(row) and row[0].strip().lower() == "original text"


def is_translatable(text: str) -> bool:
    if not text or not text.strip():
        return False
    if not HAS_JP.search(text):
        return False
    if TAG_ONLY.match(text):
        return False
    return True


def sanitize_cell(val: str) -> str:
    """Prevent stray Windows CR bytes inside CSV cell values."""
    val = val.replace("\r\n", "\n").replace("\r", "")
    return val


def read_csv_rows(path: Path) -> tuple[list[list[str]], str, str]:
    enc, nl = detect_file_meta(path)
    with path.open("r", encoding=enc, newline="") as f:
        rows = list(csv.reader(f))
    return rows, enc, nl


def write_csv_rows(path: Path, rows: list[list[str]], enc: str, nl: str) -> None:
    with path.open("w", encoding=enc, newline="") as f:
        writer = csv.writer(f, quoting=csv.QUOTE_ALL, lineterminator=nl)
        writer.writerows(rows)


def cmd_probe(data_dir: Path) -> int:
    csvs = sorted(data_dir.rglob("*.csv"))
    if not csvs:
        print(f"PROBE_EMPTY: No .csv files found under {data_dir}")
        return 1
    target = csvs[0]
    try:
        raw = target.read_bytes()
        with target.open("r+b") as f:
            f.seek(0)
            f.write(raw[:1])
            f.flush()
        print(f"PROBE_OK: Writable ({len(csvs)} CSV files under {data_dir})")
        return 0
    except PermissionError as exc:
        print(f"PROBE_PERMISSION_DENIED: {exc}")
        print("ACTION: Ask the user to enable write access (e.g. /permission danger-full-access) before editing files in data/.")
        return 2


def cmd_status(data_dir: Path, target_col: int) -> int:
    csvs = sorted(data_dir.rglob("*.csv"))
    total_files = len(csvs)
    total_jp = 0
    total_rem = 0
    total_empty_non_jp = 0
    summary = []
    for p in csvs:
        rows, enc, nl = read_csv_rows(p)
        jp_count = 0
        rem_count = 0
        empty_non_jp = 0
        for idx, row in enumerate(rows):
            if idx == 0 and is_header_row(row):
                continue
            col0 = row[0] if row else ""
            if not col0 or not col0.strip():
                continue
            cur = row[target_col].strip() if len(row) > target_col else ""
            if is_translatable(col0):
                jp_count += 1
                if not cur:
                    rem_count += 1
            else:
                if not cur:
                    empty_non_jp += 1
        total_jp += jp_count
        total_rem += rem_count
        total_empty_non_jp += empty_non_jp
        if rem_count > 0:
            summary.append({
                "file": p.relative_to(data_dir).as_posix(),
                "rows": len(rows),
                "jp": jp_count,
                "remaining": rem_count,
                "empty_non_jp": empty_non_jp,
                "cols": max((len(r) for r in rows), default=0),
                "encoding": enc,
            })
    out = {
        "total_files": total_files,
        "total_jp_rows": total_jp,
        "remaining_rows": total_rem,
        "empty_non_jp_rows": total_empty_non_jp,
        "files_with_remaining": summary,
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def cmd_copy_non_jp(data_dir: Path, target_col: int, overwrite: bool) -> int:
    """Copy non-JP / numeric / symbol / ID rows verbatim from col 0 into target_col across all CSVs."""
    csvs = sorted(data_dir.rglob("*.csv"))
    files_changed = 0
    rows_copied = 0
    for p in csvs:
        rows, enc, nl = read_csv_rows(p)
        changed = False
        for idx, row in enumerate(rows):
            if idx == 0 and is_header_row(row):
                continue
            col0 = row[0] if row else ""
            if not col0 or not col0.strip():
                continue
            if is_translatable(col0):
                continue
            while len(row) <= target_col:
                row.append("")
            if overwrite or not row[target_col].strip():
                row[target_col] = sanitize_cell(col0)
                rows_copied += 1
                changed = True
        if changed:
            write_csv_rows(p, rows, enc, nl)
            files_changed += 1
    print(f"COPIED_NON_JP {rows_copied} rows across {files_changed} files (col {target_col})")
    return 0


def cmd_next(
    data_dir: Path,
    rel_file: str,
    target_col: int,
    limit: int,
    context_n: int,
    include_filled: bool,
    ignore_cols: set[int],
) -> int:
    path = data_dir / rel_file
    rows, _, _ = read_csv_rows(path)
    header = rows[0] if rows and is_header_row(rows[0]) else []
    batch = []
    first_batch_idx = None

    for idx, row in enumerate(rows):
        if idx == 0 and is_header_row(row):
            continue
        col0 = row[0] if row else ""
        if not is_translatable(col0):
            continue
        cur = row[target_col].strip() if len(row) > target_col else ""
        if not include_filled and cur:
            continue
        if first_batch_idx is None:
            first_batch_idx = idx
        refs = {}
        for c_idx in range(1, len(row)):
            if c_idx == target_col or c_idx in ignore_cols:
                continue
            val = row[c_idx].strip()
            if val:
                label = header[c_idx] if c_idx < len(header) and header[c_idx].strip() else f"col_{c_idx}"
                refs[label] = row[c_idx]
        item = {"row": idx, "jp": col0}
        if refs:
            item["refs"] = refs
        if cur:
            item["current"] = row[target_col]
        batch.append(item)
        if len(batch) >= limit:
            break

    prev_context = []
    if first_batch_idx is not None and context_n > 0:
        for idx in range(first_batch_idx - 1, -1, -1):
            if idx == 0 and is_header_row(rows[idx]):
                continue
            row = rows[idx]
            col0 = row[0] if row else ""
            if not is_translatable(col0):
                continue
            en = row[target_col] if len(row) > target_col else ""
            prev_context.append({"row": idx, "jp": col0, "en": en})
            if len(prev_context) >= context_n:
                break
        prev_context.reverse()

    print(json.dumps({"file": rel_file, "target_col": target_col, "prev_context": prev_context, "batch": batch}, ensure_ascii=False, indent=2))
    return 0


def cmd_read_chunk(data_dir: Path, rel_file: str, target_col: int, offset: int, limit: int) -> int:
    """Read a clean chunk of translated JP rows (row | jp | en) for real read-through QA audit."""
    path = data_dir / rel_file
    rows, _, _ = read_csv_rows(path)
    jp_rows = []
    for idx, row in enumerate(rows):
        if idx == 0 and is_header_row(row):
            continue
        col0 = row[0] if row else ""
        if not is_translatable(col0):
            continue
        en = row[target_col] if len(row) > target_col else ""
        jp_rows.append({"row": idx, "jp": col0, "en": en})

    sliced = jp_rows[offset : offset + limit]
    out = {
        "file": rel_file,
        "target_col": target_col,
        "total_jp_rows": len(jp_rows),
        "offset": offset,
        "returned": len(sliced),
        "next_offset": offset + len(sliced) if offset + len(sliced) < len(jp_rows) else None,
        "rows": sliced,
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


def cmd_apply(data_dir: Path, rel_file: str, target_col: int, json_file: Path) -> int:
    path = data_dir / rel_file
    rows, enc, nl = read_csv_rows(path)
    mapping = json.loads(json_file.read_text(encoding="utf-8"))
    if not isinstance(mapping, dict):
        raise ValueError("Batch JSON must be an object mapping row_index -> translated string.")

    applied = 0
    for k, val in mapping.items():
        idx = int(k)
        if idx < 0 or idx >= len(rows):
            raise IndexError(f"Row index {idx} out of range for {rel_file} (len={len(rows)})")
        if not isinstance(val, str):
            raise ValueError(f"Translation for row {idx} must be a string.")
        while len(rows[idx]) <= target_col:
            rows[idx].append("")
        rows[idx][target_col] = sanitize_cell(val)
        applied += 1

    write_csv_rows(path, rows, enc, nl)
    print(f"APPLIED {applied} rows to {rel_file} (col {target_col})")
    return 0


def cmd_add_col(data_dir: Path, src_col: int, header_name: str) -> int:
    csvs = sorted(data_dir.rglob("*.csv"))
    updated = 0
    for p in csvs:
        rows, enc, nl = read_csv_rows(p)
        if not rows:
            continue
        new_rows = []
        for idx, row in enumerate(rows):
            r = list(row)
            while len(r) <= src_col:
                r.append("")
            if idx == 0 and is_header_row(r):
                r.append(header_name)
            else:
                r.append(sanitize_cell(r[src_col]))
            new_rows.append(r)
        write_csv_rows(p, new_rows, enc, nl)
        updated += 1
    print(f"ADDED_COL '{header_name}' (copied from col {src_col}) across {updated} CSV files")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Generic RFC-4180 CSV batch localization tool.")
    parser.add_argument("--data", required=True, help="Root folder containing .csv files")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("probe", help="Verify write permissions inside data folder")

    p_stat = sub.add_parser("status", help="Show untranslated row counts recursively")
    p_stat.add_argument("--col", type=int, default=4, help="0-based target translation column (default: 4)")

    p_copy = sub.add_parser("copy-non-jp", help="Copy non-JP / numeric / symbol / ID rows verbatim from col 0")
    p_copy.add_argument("--col", type=int, default=3, help="0-based target column (default: 3)")
    p_copy.add_argument("--overwrite", action="store_true", help="Overwrite non-empty target cells too")

    p_next = sub.add_parser("next", help="Fetch next batch of rows with rolling context")
    p_next.add_argument("file", help="Relative CSV path inside --data")
    p_next.add_argument("--col", type=int, default=4, help="0-based target translation column (default: 4)")
    p_next.add_argument("--limit", type=int, default=25, help="Rows per batch (default: 25)")
    p_next.add_argument("--context", type=int, default=4, help="Preceding context rows (default: 4)")
    p_next.add_argument("--include-filled", action="store_true", help="Include already-filled rows")
    p_next.add_argument("--ignore-cols", default="", help="Comma-separated column indices to omit from refs (e.g. 1)")

    p_read = sub.add_parser("read-chunk", help="Read clean jp/en pairs in chunks for read-through QA audit")
    p_read.add_argument("file", help="Relative CSV path inside --data")
    p_read.add_argument("--col", type=int, default=3, help="0-based target translation column (default: 3)")
    p_read.add_argument("--offset", type=int, default=0, help="0-based offset within translatable rows")
    p_read.add_argument("--limit", type=int, default=40, help="Rows per read-through chunk (default: 40)")

    p_apply = sub.add_parser("apply", help="Apply row_index -> translation JSON mapping in place")
    p_apply.add_argument("file", help="Relative CSV path inside --data")
    p_apply.add_argument("json_file", help="Path to UTF-8 JSON mapping file")
    p_apply.add_argument("--col", type=int, default=4, help="0-based target translation column (default: 4)")

    p_add = sub.add_parser("add-col", help="Append a new column copied from src-col across all CSVs")
    p_add.add_argument("--src-col", type=int, default=4, help="Source column index to copy (default: 4)")
    p_add.add_argument("--header", default="Humanized", help="Header name for the appended column")

    args = parser.parse_args()
    data_dir = Path(args.data)

    if args.cmd == "probe":
        return cmd_probe(data_dir)
    if args.cmd == "status":
        return cmd_status(data_dir, args.col)
    if args.cmd == "copy-non-jp":
        return cmd_copy_non_jp(data_dir, args.col, args.overwrite)
    if args.cmd == "next":
        ignore = {int(x) for x in args.ignore_cols.split(",") if x.strip().isdigit()}
        return cmd_next(data_dir, args.file, args.col, args.limit, args.context, args.include_filled, ignore)
    if args.cmd == "read-chunk":
        return cmd_read_chunk(data_dir, args.file, args.col, args.offset, args.limit)
    if args.cmd == "apply":
        return cmd_apply(data_dir, args.file, args.col, Path(args.json_file))
    if args.cmd == "add-col":
        return cmd_add_col(data_dir, args.src_col, args.header)
    return 1


if __name__ == "__main__":
    sys.exit(main())
