# DSH PTC (`run_code`) & Translator++ CSV Batch Workflow

Load this module whenever batch-translating, updating, or auditing Translator++ `.csv` files or running scripts via `run_code` in DeepSeek Harness (`dsh`).

## 1. DSH `run_code` Runtime Rules (Prevent Crashes & Corruption)

`run_code` executes inside an async TypeScript function body on Windows Node.js. Follow these rules every call:

1. **Always dynamically import Node modules at the top of each call:**
   ```js
   const fs = await import('node:fs/promises');
   const path = await import('node:path');
   ```
   Never use static `import ... from ...`, `export`, or CommonJS `require()`. Never assume `fs` persists across separate `run_code` calls.
2. **Never put `await` inside `.forEach()`.** Use `for (const item of items) { ... }`.
3. **Never embed translations in single-quoted JS calls** like `t('...', '...')`. Contractions (`I'm`, `don't`) break syntax. Always build a plain JS object and serialize with `JSON.stringify(obj, null, 2)`.
4. **NEVER write Python scripts inside JS template literals.** JS silently expands `\r`, `\n`, and `\u0000` / `\uXXXX` escapes inside template literals, producing syntax errors or NUL bytes in `.py` files. Always call the bundled `<skill_base>/scripts/*.py` via `tools.pwsh`, or write any custom `.py` helper strictly via `tools.write`.
5. **Never spawn Python via Node `child_process`** (`spawnSync cmd.exe EPERM`). Always invoke Python through `tools.pwsh`:
   ```js
   const res = await tools.pwsh({
     description: "Probe CSV write access",
     command: `python "${skillBase}\\scripts\\csv_batch.py" --data "${dataDir}" probe`,
     workdir: process.cwd()
   });
   ```
6. **Do NOT read `csv_batch.py` or `qa_scan.py` source code.** Just run their subcommands directly.
7. **Judge `pwsh` success by stdout markers** (`PROBE_OK`, `COPIED_NON_JP`, `APPLIED N rows`, JSON output), not only exit codes.
8. **Keep temp files outside `data/`.** Store `batch.json`, `glossary.json`, and `qa_flags.json` in `<workspace>/_tl_work/`. Delete `_tl_work/` once final QA passes.

## 2. Step 0: Write-Permission Probe & Optional Non-JP Copy

Before translating:
1. Run `python "<skill_base>\scripts\csv_batch.py" --data "<workspace>\data" probe`.
   - If `PROBE_PERMISSION_DENIED` (`PermissionError: [Errno 13]`): stop immediately and ask the user to grant write access (e.g. `/permission danger-full-access`).
2. Run `python "<skill_base>\scripts\csv_batch.py" --data "<workspace>\data" status --col <N>`.
3. If the user wants **every non-empty row** populated (including numbers, `-`, `_`, `EV001`, `cont_l/0_back` across all CSVs), run:
   ```powershell
   python "<skill_base>\scripts\csv_batch.py" --data "<workspace>\data" copy-non-jp --col <N>
   ```

## 3. Translator++ CSV Structure & Semantics

- **Deployment rule:** Translator++ deploys the **rightmost filled column** for each row.
- **Standard 5-column export:** `Original Text` (idx `0`) | `Initial` (idx `1`) | `Machine translation` (idx `2`) | `Better translation` (idx `3`) | `Best translation` (idx `4`).
- **Ignoring broken MT columns:** Pass `--ignore-cols 1` to `next` when Column 2 (`Initial`) contains garbage MTL so it never bloats context or poisons translation quality.
- **Header row rule:** Skip row `0` ONLY if `row[0].strip().lower() == "original text"`.
- **RFC-4180 parsing & stray CR hygiene:** VN CSVs contain commas, double quotes, and embedded `\n` newlines inside quoted cells. `csv_batch.py` preserves original BOM (`utf-8-sig` vs `utf-8`), `QUOTE_ALL`, and `\r\n`/`\n` line endings, and automatically strips stray `\r` bytes inside cell values on `apply`. Never use `.split(/\r?\n/)` or raw text edits on CSVs.

## 4. Bundled `scripts/csv_batch.py` Loop (Write Every Turn)

1. **Fetch next 20-25 rows with rolling context:**
   `python "<skill_base>\scripts\csv_batch.py" --data "<data>" next "<rel_file>" --col <N> --limit 25 --context 4 --ignore-cols 1`
2. **Never dump all rows at once.** Do not build `dump_lines.py` or translate multiple batches inside reasoning. Keep reasoning to 3-5 short lines per batch.
3. **Write & apply immediately:** Save `{"row_idx": "english"}` to `_tl_work/batch.json` (UTF-8 raw emojis, never `\uXXXX`, never `|n|` placeholders) and immediately run:
   `python "<skill_base>\scripts\csv_batch.py" --data "<data>" apply "<rel_file>" "_tl_work/batch.json" --col <N>`
4. **Read-through QA chunks:** After `remaining_rows: 0`, inspect clean `jp`/`en` pairs in 40-row chunks via:
   `python "<skill_base>\scripts\csv_batch.py" --data "<data>" read-chunk "<rel_file>" --col <N> --offset 0 --limit 40`
