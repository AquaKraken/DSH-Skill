# Context-Based Translation, Multi-Option Best-Pick & Dynamic Glossary

Load this module when starting any new translation project, choosing the best phrasing from multiple candidates, resolving speaker voice (`yakuwarigo`) or pronouns, or building a project's dynamic glossary.

## 1. Zero Hardcoded Character Canon

Never reuse character names, genders, titles, or game terms from outside the active project. Every project starts clean:
1. Scan the active project's speaker prefixes (`#Name`), opening rows, or character list first.
2. Record discovered names, genders, honorifics, speech registers, and recurring terms into `<workspace>/_tl_work/glossary.json`.
3. Never guess a kanji reading if a consistent reading appears elsewhere in the project files.

## 2. Multi-Option Best-Pick Protocol (Context-Driven Selection)

For any line that is nuanced, idiomatic, emotional, NSFW, or accompanied by candidate reference columns:

1. **Read full context first:** Inspect `prev_context` (3-10 preceding lines), current speaker, active listener(s), scene mood, and `_tl_work/glossary.json`.
2. **Evaluate multiple candidates internally:**
   - Compare any valid reference column (excluding garbage MT via `--ignore-cols`) strictly against `Original Text` (idx `0`).
   - For non-trivial lines, mentally compare 2-3 English options:
     - *Option A (Faithful/Direct):* Tight to exact JP meaning.
     - *Option B (Natural/Spoken):* Idiomatic English matching speaker `yakuwarigo`, age, and cadence.
     - *Option C (Heat/Tone-Matched):* Tuned for emotional punch, comedy timing, or explicit NSFW register.
3. **Pick ONE best option** on four criteria: Accuracy, Context & Perspective, Voice & Naturalness, and Technical Fidelity. Output ONLY the single winning line.

## 3. Context & Perspective Disambiguation Rules

- **Body-part & actor perspective (`my` vs. `your`):** Always verify who is performing the action on whom before translating body parts (`your nipples` vs. `my nipples`, `my belly` after creampie vs. `your belly`).
- **Solo vs. group pronouns:** Check how many characters are in the scene before choosing `her`/`him` vs. `them`.
- **Player-action buttons vs. character speech:** Translate verb-phrase choice buttons from the **player's perspective** (`Make her hold back`, `Cum inside her` / `Cum inside them`), never flipping to first-person `me` unless the button is spoken by the heroine.
- **Split-row VN sentences:** When one Japanese sentence spans 2-3 consecutive CSV rows (or ends on `.)`), read sibling rows together and split the English smoothly across those exact rows.
- **Relationship assumptions:** Do not invent a literal sibling relationship just because a character calls the player `おにいさん` (`Onii-san` / `mister` is common casual address to a young man in Japanese fiction).

## 4. Translating Character Voice (`Yakuwarigo`) & Allowed Romaji Policy

Render Japanese sentence-ending particles (`gobi`) through natural English tone, and naturalize ALL romaji sound effects into English:

| Japanese Cue | Pragmatic Meaning | Natural English Voice Strategy |
| :--- | :--- | :--- |
| `〜だよ` / `〜だね` | Casual warmth, reassurance, shared feeling | Contractions, light tags ("right?", "you know", "seriously") |
| `〜だぜ` / `〜ぞ` / `俺` / `てめえ` | Rough, brash, delinquent, masculine bravado | Blunt verbs, clipped cadence ("Cut it out", "Hell if I know") |
| `〜わ` / `〜のよ` / `わたくし` | Feminine poise, refined, or older-sister warmth | Smoother phrasing, poised diction without unreadable archaic stiffness |
| `です・ます` / `敬語` | Polite, shy, deferential, or sarcastic formality | Softer hedges ("Um, excuse me...", "I'd rather not...") or crisp polite phrasing |
| `〜でしゅ` / `〜ましゅ` | Slurred/lisp speech (drunk, dazed, shy H-scene) | Soft, breathless, or dazed cadence |
| `〜かな` / `〜かも` | Hesitant wondering, soft speculation | "I wonder if...", "Maybe...", "Might be..." |
| `〜じゃん` / `〜っしょ` | Youth slang, teasing, obvious remark | "Come on, it's totally...", "Right?", "Obviously..." |
| `〜もん` / `〜だもん` | Pouting, childish excuse, affectionate whining | "Well, because...", "I mean, come on..." |
| `ふふふ` / `へへへ` / `くすくす` | Character laugh signature | Lock ONE consistent laugh style per character in `glossary.json` |

### Allowed Japanese/Romaji Exception Policy
Zero leftover Japanese characters (`【】`, kana, kanji) or unlocalized romaji SFX (`shko-shko`, `rero-rero`, `funi-funi`, `paijiri`, `fukidashi`) anywhere in translated text, **EXCEPT**:
- Intentional character names, honorifics, and forms of address (`-san`, `-chan`, `-kun`, `-senpai`, `Onii-san`, `Onii-chan`, `Onee-san`) when using the `keep_light` honorifics policy.
- Project/game titles explicitly locked by the user.

## 5. Neutral Dynamic Glossary Schema (`_tl_work/glossary.json`)

Populate strictly from the active project (never copy placeholder tokens verbatim). `scripts/qa_scan.py` accepts this nested schema, a flat `{jp: en}` dict, or a `[{"jp": ..., "en": ...}]` list:

```json
{
  "honorifics_policy": "<keep_light OR full_english_localization>",
  "name_order": "<Given Family OR Family Given>",
  "allowed_exceptions": ["<LOCKED_NAME_OR_TITLE>"],
  "characters": {
    "<JP_NAME_1>": "<EN_NAME_1> | <M/F/N> | <speech register, age, relationship notes>"
  },
  "terms": {
    "<JP_TERM_1>": "<EN_TERM_1>"
  },
  "laughs_and_tics": {
    "<JP_LAUGH_OR_TIC>": "<EN_CANONICAL_RENDERING>"
  }
}
```

- **Compound-word boundary rule:** Do not force a short glossary term onto a longer compound with a distinct meaning (`処女` = `virgin`, whereas `処女膜` = `hymen`).
