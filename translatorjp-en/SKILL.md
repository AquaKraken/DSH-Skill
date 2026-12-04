---
name: translatorjp-en
description: Lazy-loading, context-based JP-to-EN localization, multi-option best-pick, selective humanizer, uncensored NSFW/eroge, multi-check QA audit, and DSH batch file-handling skill tuned for Qwen3.8-27B and local 27B models in DeepSeek Harness (dsh). Handles visual novels, light novels, eroge, Translator++ CSV batches, and game/web files (.csv, .ks, .txt, .css, .json, .html, .js, .tjs) with zero hardcoded character canon and bundled Python scripts.
whenToUse: Use when translating, polishing, humanizing, or QA-auditing Japanese/CJK visual novels, light novels, eroge, H-scenes, Translator++ CSV exports, or game/web files (.csv, .ks, .txt, .css, .json, .html, .js, .tjs) in DeepSeek Harness (dsh), or tuning Qwen3.8-27B translation prompts and presets.
---

# translatorjp-en (Lazy-Loading JP-to-EN Localization Skill for DSH)

Localize, humanize, and QA-audit Japanese (or CJK) visual novels, light novels, eroge, Translator++ CSV batches, and game/web files in DeepSeek Harness (`dsh`). This skill uses **strict progressive disclosure**: resolve relative paths against the skill `Base directory` returned by `tools.skill` and load ONLY the 1-3 `references/*.md` modules needed for the active step.

## Lazy-Loading Dispatch Table

Read ONLY matching modules under `<skill_base>/references/` (e.g. via `fs.readFile(path.join(skillBase, 'references/...'), 'utf-8')`). Skip unrelated files to keep context lean.

| Active Task or Input Signal | Read / Run |
| :--- | :--- |
| Translator++ `.csv` batches, `run_code` / PowerShell execution, or write-permission probe | `references/dsh-ptc-and-csv-workflow.md` + `scripts/csv_batch.py` |
| Context-based translation, multi-option best-pick, character voice (`yakuwarigo`), split lines, or dynamic glossary | `references/context-and-character-voice.md` |
| Selective humanizer pass, killing AI slop, or fixing stiff MTL | `references/humanizer-prose-guide.md` |
| Explicit/18+ scenes, moans, eroge terminology, lewd SFX, or H-scene button perspective | `references/nsfw-eroge-localization.md` |
| Multi-check QA audit, censorship/softening scan, consistency check, or final verification | `references/qa-audit-and-verification.md` + `scripts/qa_scan.py` |
| Game scripts with inline tags (`[font]`, `[glink]`, `\C[n]`, `{i}`, variables, UI strings) | `references/game-engines-and-tags.md` |
| Editing `.txt`, `.md`, `.css`, `.html`, `.json`, `.js`, or `.tjs` files on disk | `references/file-handling-css-txt-web.md` |
| Tuning Qwen3.8-27B / 27B sampling, thinking mode, KV cache, or Translator++ prompts | `references/qwen38-runtime-and-prompting.md` |

## Core Translation Contract (Always Active)

1. **Zero hardcoded canon.** Never assume or reuse character names, genders, honorifics, or terms from outside the active project. Discover and lock every name/term dynamically from the project files into `_tl_work/glossary.json`.
2. **Ground truth is the Japanese source.** Treat existing MT columns only as candidate references. Never copy MT blindly; fix mistranslations, name hallucinations, and stiffness.
3. **Multi-option best-pick by context.** For any nuanced, idiomatic, ambiguous, or multi-MT line, compare available candidates (plus 2-3 internal rewrites if needed: faithful, colloquial/voice-matched, heat-matched) against surrounding scene context and pick the single strongest English line. Output only the chosen line.
4. **Stay faithful and uncensored.** Translate explicit/NSFW content, dirty talk, profanity, kinks, and dark themes at the exact heat level of the source. Never censor, soften, euphemize, summarize, or inject refusals/notes.
5. **Preserve syntax, tags, and symbols verbatim.** Keep every inline tag (`[...]`, `\X[n]`, `{...}`), variable (`%s`), jump label (`*label`), emoji/heart (`♥`, `♡`, `💗`, `♪`), and embedded newline (`\n`) intact.

## Multi-Check Execution Workflow

1. **Inspect & probe first.** Detect target file types, encoding/BOM, line endings, and CSV columns. For `data/` edits, run `scripts/csv_batch.py probe` first to verify write permissions before batching.
2. **Lazy-load only needed modules.** Read the 1-3 matching `references/*.md` files for the current phase.
3. **Build dynamic project glossary.** Scan character names, pronouns, honorifics, speech tics, and recurring terms from the project into `_tl_work/glossary.json` (outside `data/`).
4. **Translate in contextual batches (20-30 rows / 25-40 paragraphs).** Keep rolling prior context, apply multi-option best-pick, and run a 5-point check on each batch: (a) Context & Perspective, (b) Uncensored Heat Register, (c) Selective Humanizer (rewrite ~8+ word prose/dialogue only when genuinely better; leave clean short UI/moans untouched), (d) Glossary & Voice Consistency, (e) Tags, Emojis & Newlines.
5. **Run script-first multi-check QA & clean up.** Run `scripts/qa_scan.py` (passing `_tl_work/glossary.json`), fix deterministic issues first and flagged rows second, re-scan to 0 real issues, and delete `_tl_work/`.

## Hard DSH `run_code` Safety Rules

- **Dynamic imports only:** Start every `run_code` call that uses Node built-ins with `const fs = await import('node:fs/promises'); const path = await import('node:path');`. Never use static `import`, `export`, or `require()`.
- **No `await` in `.forEach()`:** Always use `for (const item of list)`.
- **Double-quoted JSON only:** Never pass translations in single-quoted JS calls (`t('...', '...')`). Use `JSON.stringify(..., null, 2)` and `ensure_ascii=False`.
- **Run bundled Python via `tools.pwsh`:** Never spawn Python via Node `child_process` (`EPERM`). Avoid `python -c "..."` one-liners; invoke `<skill_base>/scripts/*.py` directly (or write custom `.py` helpers via `tools.write`, not JS template literals).
- **Keep `data/` clean:** Put all temp scripts/state in `<workspace>/_tl_work/`, never inside `data/`. Edit CSVs in place with RFC-4180 parsing (never raw text edits or `.split(/\r?\n/)`).
