# DSH PTC (`run_code`) & Translator++ CSV Batch Workflow

Load this module whenever batch-translating, updating, or auditing Translator++ `.csv` files or running scripts via `run_code` in DeepSeek Harness (`dsh`).

## 1. DSH `run_code` Runtime Rules (Prevent Crashes)

`run_code` executes inside an async TypeScript function body on Windows Node.js. Follow these rules every call:

1. **Always dynamically import Node modules at the top of each call:**
   ```js
   const fs = await import('node:fs/promises');
   const path = await import('node:path');
   ```
   Never use static `import ... from ...`, `export`, or CommonJS `require()`. Never assume `fs` persists across separate `run_code` calls.
2. **Never put `await` inside `.forEach()`.** Use `for (const item of items) { ... }`.
3. **Never embed translations in single-quoted JS calls** like `t('...', '...')`. English apostrophes (`I'm`, `don't`, `won't`) trigger syntax errors. Always build a plain JS object and serialize with `JSON.stringify(obj, null, 2)`.
4. **Never spawn Python via Node `child_process`** (`spawnSync cmd.exe EPERM` in sandbox). Run the bundled Python scripts through `tools.pwsh`:
   ```js
   const res = await tools.pwsh({
     description: "Probe CSV write access",
     command: `python "${skillBase}\\scripts\\csv_batch.py" --data "${dataDir}" probe`,
     workdir: process.cwd()
   });
   ```
5. **Prefer bundled scripts and `tools.write`.** Never run `python -c "..."` one-liners with nested quotes (PowerShell mangles them). If you ever need a custom `.py` helper, write it with `tools.write` rather than a JS template literal so `\uXXXX` regex escapes are never corrupted.
6. **Judge `pwsh` success by stdout markers** (`PROBE_OK`, `APPLIED N rows`, JSON output), not only exit codes, because PowerShell stderr quirks can return non-zero even after a clean write.
7. **Keep temp files outside `data/`.** Store batch JSONs and `glossary.json` in `<workspace>/_tl_work/`. Delete `_tl_work/` once final QA passes.

## 2. Step 0: Run the Write-Permission Probe First

Before starting any CSV batch loop, run:
```powershell
python "<skill_base>\scripts\csv_batch.py" --data "<workspace>\data" probe
```
- If output is `PROBE_OK`: proceed immediately.
- If output is `PROBE_PERMISSION_DENIED` (`PermissionError: [Errno 13]`): stop immediately instead of retrying in loops, and ask the user to grant write access (for example, `/permission danger-full-access` in `dsh`).

## 3. Translator++ CSV Structure & Semantics

- **Deployment rule:** Translator++ deploys the **rightmost filled column** for each row when injecting translations into the game engine.
- **Standard multi-column export:** `Original Text` (idx `0`) | MT candidate columns (idx `1`, `2`, `3`, e.g. `Initial`, `Yendex`, `Sugoi`) | `Best translation` (idx `4`).
- **Optional Humanized column (idx `5`):** Run `scripts/csv_batch.py --data "<data>" add-col --src-col 4 --header Humanized` to append a new column copied from idx `4`, leaving idx `0..4` byte-for-byte untouched.
- **Ground truth:** Always translate from `index 0` (`Original Text`). Columns `1..3` are candidate references only.
- **Header row rule:** Skip row `0` ONLY if `row[0].strip().lower() == "original text"`.
- **RFC-4180 parsing is mandatory:** VN CSVs contain commas, double quotes, and **embedded newlines inside quoted cells**. Never use `.split(/\r?\n/)` or raw text edits on CSVs.
- **Preserve file metadata:** Keep original BOM (`utf-8-sig` vs `utf-8`), `QUOTE_ALL`, and line endings (`\r\n` vs `\n`). Do not create unsolicited `_EN.csv` or `.bak` copies when editing in place.

## 4. Bundled `scripts/csv_batch.py` Loop

1. **Check status:** `python "<skill_base>\scripts\csv_batch.py" --data "<data>" status --col 4`
2. **Fetch next batch with rolling context:**
   `python "<skill_base>\scripts\csv_batch.py" --data "<data>" next "<rel_file>" --col 4 --limit 25 --context 4`
   (Add `--include-filled` when running a selective humanizer or polish pass on an existing column.)
3. **Translate & pick best option:** Write `{"row_idx": "english_translation"}` to `_tl_work/batch.json` using UTF-8 raw Unicode (never `\uXXXX`).
4. **Apply in place:** `python "<skill_base>\scripts\csv_batch.py" --data "<data>" apply "<rel_file>" "_tl_work/batch.json" --col 4`
5. Repeat until `status` reports `remaining_rows: 0`. Keep per-batch reasoning brief to avoid unnecessary context compaction. Never call external translation APIs or libraries.
