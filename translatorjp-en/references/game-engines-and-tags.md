# Game Engines, Inline Tags & UI Safety Guide

Load this module when translating game scripts, Translator++ exports, or any text containing engine markup, variables, or fixed-width UI elements.

## 1. Universal Tag Preservation Rules

- **Treat tags as immovable anchors.** Keep tag names, attribute names, quotes, colors, sizes, variable names, and closing tags exact.
- **Check spacing around inline formatting tags.** Keep normal English spaces outside inline tags:
  - Bad: `take a look at this[font size=80 color=RED]screen[resetfont]now`
  - Good: `take a look at this [font size=80 color=RED]screen[resetfont] now`
- **Never translate code identifiers.** Never translate jump labels (`*start`, `*route_a`), filenames (`storage="chapter01.ks"`), variable expressions (`f.flag=1`), or CSS/JS selectors (`#bgmovie`).
- **Keep quote delimiters balanced.** Inside double-quoted tag attributes (`text="..."`), never place raw ASCII `"` inside the translated value; replace inner dialogue quotes with single quotes `'...'`.

## 2. Engine-Specific Syntax & Pitfalls

### TyranoScript / TyranoBuilder (`.ks`)

- **Inline dialogue tags:** `[font ...]`, `[resetfont]`, `[r]`, `[p]`, `[l]`, `[ruby text="..."]`, `[emb exp="..."]`.
- **Speaker lines:** Lines starting with `#Name` set the speaker name box. Translate the display name consistently with the project glossary; keep `#` attached with no extra line break.
- **Choice buttons (`[glink text="..."]`):** Older TyranoScript strips regular ASCII spaces inside `[glink]` text or breaks layout on long English strings. Keep button text punchy (under 24-30 characters per line), avoid raw double quotes inside `text="..."`, and use `&nbsp;` / `<br>` if the export pipeline expects HTML-safe wrapping.
- **Alert/confirm dialogs (`[tb_alert_dialog]` / `[tb_confirm_dialog]`):** Keep `label_ok` short ("OK", "Start", "Yes") and avoid raw ASCII quotes inside `text="..."`.
- **Protected files:** Never translate engine/plugin code under `data/others/plugin/` or `data/scenario/system/` (`builder.ks`, `tyrano.ks`, `live2d.ks`, preload `_*.ks`), and leave font-stack config lines intact.

### RPG Maker MV / MZ / VX Ace (`JSON` / `rvdata2`)

- **Escape codes to preserve verbatim:** `\V[n]` (variable), `\N[n]` (actor name), `\P[n]` (party member), `\C[n]` (color), `\I[n]` (icon), `\G` (currency), `\{`, `\}`, `\.`, `\|`, `\!`, `\^`, `\$`, `\\`.
- **Line-width awareness:** Standard 4-line dialogue boxes with face portraits fit roughly 42-48 characters per line (52-58 without portrait). Keep item/skill names concise so battle menus do not clip.

### Ren'Py (`.rpy`)

- **Inline tags & interpolation:** Preserve `{i}...{/i}`, `{b}...{/b}`, `{color=#...}...{/color}`, `{w}`, `{p}`, `{nw}`, and Python interpolations `[player_name]`, `[score!q]`.
- **Escaping:** Escape literal quotes `\"`, percent signs `%%` (when needed), and square brackets `[[` inside string literals.

### KiriKiri / KAG (`.ks` / `.tjs`) & Translator++ Grids

- **KAG tags:** Preserve `[r]`, `[l]`, `[p]`, `[cm]`, `[er]`, `[ch text="..."]`, and `@tag` command lines.
- **Translator++ CSV grids:** Maintain exact row/line indexing. Never merge two rows into one or split one row into two unless the cell already contains `\n` or `[r]`. For full CSV batch rules, load `references/dsh-ptc-and-csv-workflow.md`.

## 3. UI & Choice Button Conciseness Rules

English text expands 30-60% compared to Japanese. For buttons, menus, skill names, and popups:

- Prefer punchy 2-5 word labels over literal clauses:
  - Literal: `"Open the Character Costume Selection Screen right now"`
  - UI-safe: `"Change Costume"`
- Keep confirm/back/menu buttons to 1-2 words (`Start`, `Continue`, `Back`, `Save`, `Load`, `Quit`, `End`).
- Keep album/CG unlock titles cleanly capitalized and concise.

## 4. Post-Translation Tag Checklist

1. Line/row count matches source 1-to-1.
2. Every `[font]` has its matching `[resetfont]` (and every `{tag}` has `{/tag}`).
3. No broken quotes (`""` or unescaped `\"` inside attributes).
4. Zero accidental translation of `*labels`, filenames, or JS expressions.
5. UI and choice labels fit within screen width without clipping.
