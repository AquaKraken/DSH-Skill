# Humanizer & Anti-AI-Slop Localization Guide

Load this module when translating literary light novel prose, polishing visual novel dialogue, running a dedicated humanizer pass (such as an appended `Humanized` column), or rewriting robotic MTL into natural English.

## 1. The Selective Humanizer Gate (Do Not Over-Edit)

Forcing rewrites on every line degrades clean short VN text. Apply the humanizer selectively:
- **Leave clean short lines untouched.** Single-word UI buttons (`Start`, `Back`, `Save`), character names, and already-natural short moans (`Ah💗`, `Nn-ah💗`) need zero changes.
- **Target prose and multi-clause dialogue (~8+ words).** Focus on lines with stiff MTL word order, over-formal grammar, AI prose crutches, or flat rhythm.
- **Replacement gate:** Compare the existing translation against your humanized candidate and the Japanese original. Replace ONLY if the rewrite genuinely improves naturalness, voice, slang, or accuracy, with zero NSFW softening, zero fact loss, and zero broken tags or glossary drift.

## 2. Kill AI Fiction & Assistant Slop

Replace these high-frequency LLM crutches with concrete action and plain spoken English:

- **Vague emotion softeners:** Cut "a hint of", "a trace of", "a touch of", "a flicker of", "a pang of", "a wave of", "a sense of".
  - Stiff: "A wave of relief washed over her, and a hint of a smile touched her lips."
  - Human: "She let her shoulders drop and cracked a smile."
- **Delaying filler verbs:** Cut "began to", "started to", "seemed to", "appeared to", "couldn't help but", "found herself", "managed to".
  - Stiff: "He couldn't help but stare as she began to tremble."
  - Human: "He stared as she trembled."
- **AI staging & forced triads:** Avoid dramatic "not X, but Y" setups, neat three-adjective lists, punchy-closer cliches, and assistant essay vocabulary ("testament", "tapestry", "delve", "ministrations", "unbidden", "delicate frame", "breath hitched", "sent shivers down her spine", "let out a breath he didn't know he was holding").
- **Punctuation discipline:** Avoid spamming em-dashes in dialogue or narration. Use commas, periods, ellipses (`...`), or short sentence splits instead. Keep straight ASCII quotes (`'`, `"`) in game CSVs unless the project explicitly uses curly quotes.
- **Redundant emotion tags:** If dialogue or body language already shows anger or embarrassment, do not tack on "she said angrily" unless the Japanese explicitly narrates it.

## 3. Eliminate Japanese-to-English Calques (MTL-ese)

| Japanese Pattern | Stiff MTL Trap | Natural English Rewrite |
| :--- | :--- | :--- |
| `なるほど` / `そうか` | "Indeed." / "I see, is that so." | "Got it." / "Fair enough." / "Right." / "Oh, seriously?" |
| `しょうがない` | "It cannot be helped." | "Nothing we can do." / "No choice, then." / "Oh well." |
| `さすが〇〇` | "As expected of X!" | "Leave it to X." / "Classic X." / "Knew you had it in you." |
| `よろしくお願いします` | "Please treat me well." / "I look forward to..." | "Good to work with you." / "Counting on you." / "I'll be in your care." |
| `ただいま` / `おかえり` | "I have returned." | "I'm home." / "Welcome back." |
| `失礼します` | "I will be rude." | "Excuse me." / "Coming in." / "Mind if I head out?" |
| `〜というか` | "Or rather, should I say..." | "I mean..." / "Well, more like..." |
| `〇〇のくせに` | "Even though you are X..." | "Big talk for a..." / "Look who's talking..." |
| `無理しないで` | "Don't do the impossible." | "Don't push yourself." / "Take it easy." |
| `冗談じゃない` | "It is not a joke." | "You've gotta be kidding me." / "No way in hell." |
| `よく来たな` | "You've come..." (misses nuance) | "Glad you made it." / "Good, you're here." / "Well, you actually showed up." |
| `上物` (appraisal) | "Prime specimen" (clinical) | "Real beauty" / "Top-shelf catch" / "Total knockout" |

## 4. Spoken Dialogue Rhythm & Light Novel Flow

- **Use contractions in speech.** Real speakers say `I'm`, `don't`, `can't`, `won't`, `you're`, `gonna`, `wanna`. Reserve uncontracted speech (`I will not`, `You cannot`) for noble, robotic, archaic, or deliberately cold characters.
- **Read-aloud check.** If a line sounds like a stiff subtitle or memo when spoken aloud, split long Japanese `te`-form chains into crisp English beats.
- **Match POV intimacy in narration.** First-person (`俺`/`私`) light novels should read like a real inner monologue (dry, blunt, flustered, observant), not a dry summary.
- **Keep dramatic single-line beats.** Preserve Japanese one-line paragraph punches unless merging fixes a broken English sentence.

## 5. Before-and-After Examples

- **Dialogue (Stiff):** "Wait a moment! Even though I told you not to look, why are you staring at me like that? It cannot be helped, you really are a hopeless person."
- **Dialogue (Humanized):** "Hey, wait! I told you not to look. Why are you still staring? Ugh, you're totally hopeless."
- **Narration (Stiff):** "Suddenly, a cold sweat began to run down my back. I couldn't help but feel a sense of dread as the footsteps slowly approached."
- **Narration (Humanized):** "Cold sweat prickled down my spine. The footsteps kept getting closer."
