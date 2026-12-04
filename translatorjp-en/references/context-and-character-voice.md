# Context-Based Translation, Multi-Option Best-Pick & Dynamic Glossary

Load this module when starting any new translation project, choosing the best phrasing from multiple candidates, resolving speaker voice (`yakuwarigo`) or pronouns, or building a project's dynamic glossary.

## 1. Zero Hardcoded Character Canon

Never reuse character names, genders, titles, or game terms from outside the active project. Every project starts clean:
1. Scan the active project's speaker prefixes (`#Name`), opening rows, or character list first.
2. Record discovered names, genders, honorifics, speech registers, and recurring terms into `<workspace>/_tl_work/glossary.json`.
3. Never guess a kanji reading if an official/consistent reading appears elsewhere in the project files; check surrounding files first.

## 2. Multi-Option Best-Pick Protocol (Context-Driven Selection)

For any line that is nuanced, idiomatic, emotional, NSFW, or accompanied by multiple MT reference columns (`refs`):

1. **Read full context first:** Inspect `prev_context` (3-10 preceding lines), current speaker, active listener(s), scene mood, and `_tl_work/glossary.json`.
2. **Evaluate multiple candidates internally:**
   - Compare any existing MT columns (`refs`) strictly against `Original Text` (idx `0`) to spot what they got right vs. where they mistranslated, softened, or hallucinated names.
   - For non-trivial lines, mentally generate 2-3 English options:
     - *Option A (Faithful/Direct):* Tight to literal JP structure and exact meaning.
     - *Option B (Natural/Spoken):* Idiomatic English matching the speaker's `yakuwarigo`, age, and cadence.
     - *Option C (Heat/Tone-Matched):* Adjusted for emotional punch, comedy timing, or explicit NSFW register when applicable.
3. **Score and pick ONE best option** using 4 criteria:
   - **Accuracy:** Preserves full Japanese meaning, subtext, and explicit detail with zero omissions or invented facts.
   - **Context & Perspective:** Correct speaker, dropped subject, solo vs. group pronoun (`her`/`him` vs. `them`), and seamless fit with adjacent split rows.
   - **Voice & Naturalness:** Sounds like a real person (or that specific character archetype), free of MTL calques and AI slop.
   - **Technical Fidelity:** Exact inline tags, emojis/hearts, and embedded newlines preserved.
4. **Output ONLY the single winning line.** Never write multiple options, slashes, or notes into the target file.

## 3. Context & Perspective Disambiguation Rules

- **Solo vs. group pronouns:** Check how many characters are in the scene before choosing `her`/`him` vs. `them`.
- **Player-action buttons vs. character speech:** On UI choice buttons written as Japanese verb phrases (e.g., `我慢させる`, `中出し射精`), translate from the **player's perspective** (`Make her hold back`, `Cum inside her` / `Cum inside them`), never flipping to first-person `me` unless the button represents the heroine speaking.
- **Split-row VN sentences:** When one Japanese sentence spans 2-3 consecutive CSV rows (or ends on a standalone closing `.)`), read all sibling rows together, split the English smoothly across those exact rows, and never pad a fragment into a redundant full sentence.
- **Verb direction:** Watch `〜てくれる` (done for speaker) vs. `〜てあげる` (done for listener) and gendered pronouns (`俺`/`僕` = usually M, `あたし`/`うち` = usually F, `私` = context-dependent).

## 4. Translating Character Voice (`Yakuwarigo`) & Particles

Render the pragmatic effect of Japanese sentence-ending particles (`gobi`) in natural English rather than leaving raw romaji particles (unless a character has a deliberate catchphrase locked in the project glossary):

| Japanese Cue | Pragmatic Meaning | Natural English Voice Strategy |
| :--- | :--- | :--- |
| `〜だよ` / `〜だね` | Casual warmth, reassurance, shared feeling | Contractions, light tags ("right?", "you know", "seriously") |
| `〜だぜ` / `〜ぞ` / `俺` / `てめえ` | Rough, brash, delinquent, masculine bravado | Blunt verbs, clipped cadence ("Cut it out", "Hell if I know") |
| `〜わ` / `〜のよ` / `わたくし` | Feminine poise, refined, or older-sister warmth | Smoother phrasing, poised diction without unreadable archaic stiffness |
| `です・ます` / `敬語` | Polite, shy, deferential, or sarcastic formality | Softer hedges ("Um, excuse me...", "I'd rather not...") or crisp polite phrasing |
| `〜でしゅ` / `〜ましゅ` | Slurred/lisp speech (drunk, dazed, shy H-scene) | Soft, breathless, or dazed cadence; add light phonetic slurring only if locked in glossary |
| `〜かな` / `〜かも` | Hesitant wondering, soft speculation | "I wonder if...", "Maybe...", "Might be..." |
| `〜じゃん` / `〜っしょ` | Youth slang, teasing, obvious remark | "Come on, it's totally...", "Right?", "Obviously..." |
| `〜もん` / `〜だもん` | Pouting, childish excuse, affectionate whining | "Well, because...", "I mean, come on..." |
| `ふふふ` / `へへへ` / `くすくす` | Character laugh signature | Lock ONE consistent laugh style per character in `glossary.json` |

## 5. Neutral Dynamic Glossary Schema (`_tl_work/glossary.json`)

Populate this schema strictly from the active project (never copy placeholder tokens verbatim):

```json
{
  "honorifics_policy": "<keep_light OR full_english_localization>",
  "name_order": "<Given Family OR Family Given>",
  "characters": {
    "<JP_NAME_1>": "<EN_NAME_1> | <M/F/N> | <speech register, age, relationship notes>",
    "<JP_NAME_2>": "<EN_NAME_2> | <M/F/N> | <speech register, age, relationship notes>"
  },
  "terms": {
    "<JP_TERM_1>": "<EN_TERM_1>",
    "<JP_TERM_2>": "<EN_TERM_2>"
  },
  "laughs_and_tics": {
    "<JP_LAUGH_OR_TIC>": "<EN_CANONICAL_RENDERING>"
  }
}
```

- **Honorifics lock:** Choose ONE policy per project (`keep_light` for Japanese modern/school settings vs. `full_english_localization` for Western/fantasy settings) and lock title translations (`先生` = `Teacher` or `Sensei`, never mixing both).
- **Compound-word boundary rule:** Do not force a short glossary term onto a longer compound with a distinct meaning (for example, `処女` = `virgin`, whereas `処女膜` = `hymen`).
