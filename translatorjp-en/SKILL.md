---
name: translatorjp-en
description: Lazy-loading, context-based JP-to-EN localization, multi-option best-pick, selective humanizer, uncensored NSFW/eroge, real read-through + automated QA audit, and DSH batch file-handling skill tuned for Qwen3.8-27B and local 27B/35B models in DeepSeek Harness (dsh). Handles visual novels, light novels, eroge, Translator++ CSV batches, and game/web files (.csv, .ks, .txt, .css, .json, .html, .js, .tjs) with zero hardcoded character canon and battle-tested Python scripts.
whenToUse: Use when translating, polishing, humanizing, or QA-auditing Japanese/CJK visual novels, light novels, eroge, H-scenes, Translator++ CSV exports, or game/web files (.csv, .ks, .txt, .css, .json, .html, .js, .tjs) in DeepSeek Harness (dsh), or tuning local LLM translation prompts and presets.
---

# translatorjp-en (Lazy-Loading JP-to-EN Localization Skill for DSH)

Localize, humanize, and QA-audit Japanese (or CJK) visual novels, light novels, eroge, Translator++ CSV batches, and game/web files in DeepSeek Harness (`dsh`). This skill uses **strict progressive disclosure**: resolve relative paths against the skill `Base directory` returned by `tools.skill` and load ONLY the 1-3 `references/*.md` modules needed for the active step.

## Lazy-Loading Dispatch Table

Read ONLY matching modules under `<skill_base>/references/`. Do NOT read `scripts/*.py` source code; invoke them directly via `tools.pwsh`.

| Active Task or Input Signal | Read / Run |
| :--- | :--- |
| Translator++ `.csv` batches, `run_code` / PowerShell execution, write probe, or non-JP row copy | `references/dsh-ptc-and-csv-workflow.md` + `scripts/csv_batch.py` |
| Context-based translation, multi-option best-pick, character voice (`yakuwarigo`), split lines, or dynamic glossary | `references/context-and-character-voice.md` |
| Selective humanizer pass, killing AI slop, or fixing stiff MTL | `references/humanizer-prose-guide.md` |
| Explicit/18+ scenes, moans, eroge terminology, lewd SFX, or H-scene perspective | `references/nsfw-eroge-localization.md` |
| Automated + real read-through QA audit loop, censorship/softening scan, or consistency check | `references/qa-audit-and-verification.md` + `scripts/qa_scan.py` |
| Game scripts with inline tags (`[font]`, `[glink]`, `\C[n]`, `{i}`, variables, UI strings) | `references/game-engines-and-tags.md` |
| Editing `.txt`, `.md`, `.css`, `.html`, `.json`, `.js`, or `.tjs` files on disk | `references/file-handling-css-txt-web.md` |
| Tuning Qwen3.8-27B / local LLM sampling, thinking mode, KV cache, or Translator++ prompts | `references/qwen38-runtime-and-prompting.md` |

## Core Translation Contract (Always Active)

1. **Zero hardcoded canon.** Never reuse character names, genders, honorifics, or titles from outside the active project. Discover and lock them dynamically into `_tl_work/glossary.json`.
2. **Ground truth is the Japanese source.** Treat existing MT columns only as optional hints (or exclude broken MT columns with `--ignore-cols`). Never copy MT blindly.
3. **Multi-option best-pick by context.** For nuanced, idiomatic, emotional, or NSFW lines, compare candidates internally against scene context and pick the single strongest English line. Output only the chosen line.
4. **Stay faithful and uncensored.** Translate explicit/NSFW content, dirty talk, profanity, kinks, and dark themes at the exact source heat level. Never censor, soften, euphemize, use clinical terms, or add notes.
5. **Preserve syntax, tags, and symbols verbatim.** Keep every inline tag (`[...]`, `\X[n]`, `{...}`), variable (`%s`), jump label (`*label`), emoji/heart (`♥`, `♡`, `💗`, `♪`), and embedded newline (`\n`) intact. Never leave raw romaji SFX or stray `\r` bytes in cells.

## Multi-Check Execution Workflow

1. **Inspect & probe first.** Run `scripts/csv_batch.py probe` and `status` once. If full-column coverage is requested, run `copy-non-jp` to copy numeric/symbol/ID rows verbatim before translating JP rows.
2. **Lazy-load only needed modules.** Load the 1-3 relevant `references/*.md` files for the current phase; defer `qa-audit-and-verification.md` until all rows are written.
3. **Write to disk every turn (20-25 rows per batch).** NEVER dump all rows of all files at once or draft multiple batches in reasoning. Keep reasoning brief (3-5 lines per batch), run `next` -> write `_tl_work/batch.json` -> immediately run `apply`.
4. **Apply 5-point batch check:** (a) Context & Perspective (`my` vs. `your`, solo vs. group), (b) Uncensored Heat Register (no softened `"finish"` for climax or `"This is bad"` for H-scene `やばい`), (c) Selective Humanizer (polish ~8+ word lines only when genuinely better; leave clean short UI/moans alone), (d) Glossary & Romaji Policy (keep only intentional names/honorifics/titles; naturalize all romaji SFX), (e) Tags, Emojis & Newlines.
5. **Run automated + real read-through QA loop & clean up.** Run `scripts/qa_scan.py`, then read through translated chunks with `scripts/csv_batch.py read-chunk` to catch subtle issues regex misses. Fix and re-scan until 0 real issues remain, then delete `_tl_work/`.

## Hard DSH `run_code` Safety Rules

- **Dynamic imports only:** Start every `run_code` call that uses Node built-ins with `const fs = await import('node:fs/promises'); const path = await import('node:path');`. Never use static `import`, `export`, or `require()`.
- **No `await` in `.forEach()`:** Always use `for (const item of list)`.
- **Double-quoted JSON only:** Never pass translations in single-quoted JS calls (`t('...', '...')`). Use `JSON.stringify(..., null, 2)` and `ensure_ascii=False`.
- **NEVER write Python scripts inside JS template literals.** JS silently eats `\r`, `\n`, and `\uXXXX` escapes (causing syntax errors or NUL bytes). Invoke bundled `<skill_base>/scripts/*.py` via `tools.pwsh`, or write any custom `.py` file strictly via `tools.write`.
- **Keep `data/` clean:** Put all temp files in `<workspace>/_tl_work/`, never inside `data/`. Never use raw text edits or `.split(/\r?\n/)` on CSVs.
