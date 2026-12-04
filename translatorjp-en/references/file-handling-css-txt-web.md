# DSH File Handling Guide (.txt, .md, .css, .html, .json, .js, .tjs)

Load this module when reading, translating, or patching non-CSV text, web, stylesheet, or script files on disk in DeepSeek Harness (`dsh`). For Translator++ `.csv` batch workflows, load `references/dsh-ptc-and-csv-workflow.md` instead.

## 1. Universal File Safety Rules in DSH

- **Inspect before modifying.** Check file size, encoding, BOM, and newline style (`CRLF` vs `LF`) first. Never overwrite a large file blindly.
- **Respect in-place vs. backup intent.** If the user asks to edit in place with no backups, edit directly without creating `_EN` or `.bak` copies. Otherwise, keep outputs cleanly separated when patching unfamiliar folders.
- **Encoding hygiene:**
  - Preserve original BOM (`utf-8-sig` vs `utf-8`) and line endings. Default to UTF-8 without BOM for new `.ks`, `.css`, `.json`, `.js`, `.html`, and `.tjs` files unless a legacy engine requires Shift-JIS (`cp932`).
  - If older JP `.txt` or `.ks` files produce mojibake, test `cp932` / `shift_jis` or `utf-16` before translating.
- **No interactive shell commands.** Never run `pause`, `more`, `less`, or interactive prompts in headless `dsh` sessions.

## 2. Plain Text & Light Novels (`.txt`, `.md`)

- **Chunking large files:** Split at chapter headers, scene dividers (`***`, `---`, `◇`), or blank-line paragraph boundaries (~1,500-2,500 JP characters or 25-40 paragraphs per chunk). Never split mid-sentence or mid-dialogue.
- **Rolling context:** Carry the last 2-3 translated paragraphs plus the compact project glossary into the next chunk so pronouns, tense, and tone never drift.
- **Preserve layout:** Keep chapter headings, scene breaks, Markdown formatting (`#`, `*`, `>`), and dramatic single-line LN beats intact.
- **Verification:** Confirm zero dropped tail paragraphs, zero leftover Japanese characters, and clean UTF-8 encoding.

## 3. Stylesheets (`.css`)

- **NEVER translate:** Selectors (`.message_inner`, `#bgmovie`, `.btn_18_red`), property names (`font-size`, `line-height`), units (`px`, `em`, `%`), colors, or `@import` / `url(...)` asset paths.
- **Translate ONLY if present:** Human-readable Japanese strings inside `content: "..."` pseudo-elements (or comments if explicitly requested).
- **Common JP-to-EN game CSS fixes:**
  - **English word wrapping:** Switch dialogue boxes from `word-break: break-all;` to `word-break: normal; overflow-wrap: break-word;` so English words do not slice mid-word.
  - **Font stack:** Prepend readable Latin fonts ahead of Japanese fallbacks (`font-family: "Segoe UI", "Noto Sans", "Meiryo", sans-serif;`).
  - **Default text color regression (TyranoScript/NW.js):** If unstyled dialogue turns black while `[font color=...]` still works, append a non-`!important` rule:
    ```css
    .message_inner, .message_inner span { color: #ffffff; }
    ```
- **Verification:** Check balanced `{` `}` braces and valid `;` terminators; confirm no selector names changed.

## 4. HTML & UI Templates (`.html`, `.htm`)

- **Translate ONLY:** Visible text nodes between tags, `<title>`, and user-facing attributes (`placeholder`, `title`, `alt`, `aria-label`, `value` on submit/button inputs).
- **NEVER translate:** Tag names, `id`, `class`, `href`, `src`, `data-*` attributes, inline JS event code, or CSS inside `<style>`.
- **Entity safety:** Keep `&nbsp;`, `&lt;`, `&gt;`, `&amp;`, and `<br>` intact; avoid unescaped `<` or `>` inside translated text nodes.

## 5. Structured Data (`.json`, `.yaml`)

- **JSON (`.json`):**
  - Translate string **values** only; never alter object keys, IDs, paths, or booleans/numbers.
  - Write with `JSON.stringify(..., null, 2)` or Python `json.dump(..., ensure_ascii=False, indent=2)` so quotes, newlines, and raw Unicode emojis stay valid.
  - Always verify after writing: `python -m json.tool <file> > nul` (Windows) or `python -c "import json; json.load(open('file.json', encoding='utf-8'))"`.
- **YAML (`.yaml`, `.yml`):**
  - Quote translated strings containing colons (`: `), hashes (`#`), brackets, or leading symbols so YAML parsing never breaks.

## 6. JavaScript & Engine Config Files (`.js`, `.tjs`)

- **Translate ONLY user-facing UI strings:** Examples include `tyrano/lang.js` (Save/Load/Menu prompts), `package.json` (`"title"`), and dialogue/UI string tables.
- **NEVER alter:** Variable/function names, object keys, regexes, file paths, or `Config.tjs` semicolon-prefixed keys (`;defaultChColor=0xffffff`, `;scWidth=1920`).
- **Quote safety:** Match the surrounding quote delimiter (`'` or `"`) and escape internal matching quotes (`\'` or `\"`).
- **Verification:** Always syntax-check edited `.js` files with `node --check <file.js>`.
