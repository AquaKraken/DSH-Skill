# Multi-Check QA Audit & Verification Guide

Load this module when auditing completed translations across a folder of `.csv` or script files, verifying zero censorship/softening, enforcing dynamic project glossary consistency, or running final pre-delivery checks in `dsh`.

## 1. Speed-First Rule: Run Bundled `scripts/qa_scan.py` First

Never manually re-read hundreds of clean rows in context. Run the bundled generic scanner via `tools.pwsh`:

```powershell
python "<skill_base>\scripts\qa_scan.py" --data "<workspace>\data" --col 4 --glossary "<workspace>\_tl_work\glossary.json" --out "<workspace>\_tl_work\qa_flags.json"
```

The scanner uses zero hardcoded character names. It dynamically loads every entry in `_tl_work/glossary.json` (if present) and exports ONLY flagged rows to `_tl_work/qa_flags.json`.

## 2. Five-Layer Multi-Check Audit Spec

Every finished project should pass all five checks:

1. **Check 1: Censorship, Refusals & Softening**
   - Catches LLM refusal/meta leaks (`as an AI`, `I cannot translate`, `censored`, `Note:`, `TL:`), asterisk censoring (`f***`, `p***y`), and clinical/euphemistic softening (`private parts`, `intimate area`, `throbbing member`, `prime specimen`).
   - **Smart false-positive triage:** Genuine in-character lines like `"I can't hold back"` (`我慢できない`) or `"I can't move"` (`力入らない`) are faithful translations, not refusals. Always verify against `col0`.
2. **Check 2: Dynamic Glossary & Cross-File Consistency**
   - Enforces every name, honorific, title, laugh, and recurring term recorded in `_tl_work/glossary.json`.
   - Flags identical duplicate JP lines (`col0`) that received different EN translations across files, while allowing intentional context differences (for example, solo `"Cum inside her♥"` vs. multi-partner `"Cum inside them♥"`).
   - Respects compound-word boundaries (such as `処女膜` = `hymen` vs. `処女` = `virgin`).
3. **Check 3: Context, Perspective & Multi-Option Sanity**
   - Spot-check player-action buttons and subjectless H-lines to confirm pronouns match the active speaker and listener count.
   - Review `mt_verbatim_long` flags (lines >= 24 chars copied verbatim from an MT reference column) to ensure no stiff or hallucinated MT line slipped through unedited.
4. **Check 4: Selective Humanizer & AI-Slop Check**
   - Reviews `ai_slop` flags (`a hint of`, `a wave of`, `couldn't help but`, `let out a breath`, `ministrations`, `tapestry`) on prose lines and rewrites them into crisp spoken or literary English without softening NSFW.
5. **Check 5: Technical & Formatting Integrity**
   - Zero CSV parse errors, zero empty translatable cells, zero leftover JP characters (excluding intentional font-stack config lines), zero literal `\uXXXX` escapes.
   - Exact inline tag balance (`[...]`, `\X[n]`, `{...}`, `%s`), exact emoji/heart count, and exact embedded newline (`\n`) and tab (`\t`) counts compared to `col0`.

## 3. Fast Two-Tier Fix Loop

1. **Tier 1 (Deterministic global pass):** Fix uniform glossary/name drifts, unescape `\uXXXX`, restore dropped trailing `\n`, and strip stray meta prefixes across all files in one script run.
2. **Tier 2 (Targeted contextual LLM fixes):** Pull ONLY remaining real flags in batches of 25-35 rows with 2-3 surrounding context lines, pick the strongest rewrite using the multi-option best-pick rules, and apply via `scripts/csv_batch.py apply`.

## 4. Re-Scan, Cleanup & Concise Report

1. Re-run `scripts/qa_scan.py` until **0 real issues** remain (with any remaining flags confirmed as documented false positives).
2. Delete `<workspace>/_tl_work/` completely so zero temp scripts or JSON files remain.
3. Output a compact report:
   - Dynamic project glossary enforced
   - Counts fixed per category (`Censorship/Softening | Consistency | Slang/AI-Slop | Tags/Emojis/Newlines | Leftover JP/Empty`)
   - Final status (`PASS` / `FAIL`)
