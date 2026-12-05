# Multi-Check QA Audit & Read-Through Verification Guide

Load this module ONLY after all translatable rows have been written, when auditing completed translations across a folder of `.csv` or script files in `dsh`.

## 1. Two-Stage Audit Rule: Script Scan + Real Read-Through

Automated regex scans catch technical bugs fast, but they cannot catch awkward sentences, perspective flips (`my` vs. `your`), or subtle softening. Always run BOTH stages in a loop until 0 real issues remain:

### Stage A: Automated Scan (`scripts/qa_scan.py`)
Run via `tools.pwsh`:
```powershell
python "<skill_base>\scripts\qa_scan.py" --data "<workspace>\data" --col <N> --mt-cols 1 --glossary "<workspace>\_tl_work\glossary.json" --out "<workspace>\_tl_work\qa_flags.json" --check-all-rows
```
The scanner automatically checks:
- Empty cells on JP rows (and non-JP rows when `--check-all-rows` is set)
- Stray `\r` bytes or literal `|n|` placeholders inside cell values
- Leftover Japanese characters (kana, kanji, `【】`) and literal `\uXXXX` leaks
- Inline tag balance (`[...]`, `\X[n]`, `{...}`, `%s`), emoji/heart counts, and embedded `\n` / `\t` counts
- Censorship, refusals, asterisk censoring, clinical/euphemistic softening, spelling bugs (`cuming`, `cumed`)
- Unlocalized romaji SFX (`shko-shko`, `rero-rero`, `funi-funi`, `pachu-pachu`, `piku-piku`, `nychi-nychi`, `gyuu`, `nn-v`, `paijiri`)
- Em-dashes (`—`), AI prose slop, and long verbatim MT copies
- Dynamic glossary consistency (accepting nested dict, flat dict, or list formats, with singular/plural tolerance) and cross-file duplicate-JP consistency

### Stage B: Real File Read-Through (`scripts/csv_batch.py read-chunk`)
Never stop at `total_flags: 0` without reading the actual translated files in 30-40 row chunks:
```powershell
python "<skill_base>\scripts\csv_batch.py" --data "<workspace>\data" read-chunk "<rel_file>" --col <N> --offset 0 --limit 40
```
On each chunk, check `jp` vs. `en` directly for:
1. **Hidden censorship or softening:** Softened `"finish"` / `"finished"` where the JP literally uses `イく` / `出す` in H-scenes, or literal `"This is bad"` for H-scene `やばい`.
2. **Perspective & body-part flips:** Verify `"my"` vs. `"your"` and `"her"` vs. `"them"` against who is performing the action in that scene.
3. **Allowed Japanese/romaji exception check:** Confirm zero leftover Japanese characters or unlocalized romaji SFX, EXCEPT intentional kept names, honorifics (`-san`, `-chan`, `-kun`, `-senpai`, `Onii-san`, `Onii-chan`), and explicitly locked project titles.
4. **Awkward literal sentences:** Smooth out passive JP word order, weird metaphors, or clunky prepositions into natural spoken English.

## 2. Smart False-Positive Triage

- Genuine in-character lines like `"I can't hold back"` (`我慢できない`) or `"I can't move"` (`力入らない`) are faithful translations, not AI refusals.
- Compound-word boundaries (`処女膜` = `hymen` vs. `処女` = `virgin`) and intentional solo/group splits (`"Cum inside her"` vs. `"Cum inside them"`) are valid.

## 3. Fix, Re-Scan & Cleanup Loop

1. Apply fixes in batches via `scripts/csv_batch.py apply --col <N>`.
2. Re-run `scripts/qa_scan.py` and verify fixed rows until **0 real issues** remain across all CSV files.
3. Delete `<workspace>/_tl_work/` completely.
4. Output a compact final table: `File | Total Rows | Non-JP Copied | Improved | Audit Fixes | Status (PASS/FAIL)`.
