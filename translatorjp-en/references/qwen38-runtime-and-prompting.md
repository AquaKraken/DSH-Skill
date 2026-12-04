# Qwen3.8-27B & Local 27B Runtime, Sampling & Prompting Guide

Load this module when tuning model settings, thinking/reasoning effort, KV cache efficiency, or external Translator++ system prompts for Qwen3.8-27B and similar local 27B backends.

## 1. Model Variant & Backend Notes

- **NSFW / Eroge / Dark LN:** Use an abliterated or uncensored 27B checkpoint (or an opt-in uncensored LoRA toggle). Standard safety-tuned checkpoints may soften or refuse explicit H-scenes.
- **Quantization tip for JP-to-EN:** Prefer `UD-Q4_K_XL`, `Q4_K_M`, `Q5_K_M`, or `Q6_K`. Avoid English-only imatrix quants if Japanese idiom nuance degrades.
- **DSH reasoning effort:** On Qwen3.8-27B in DSH, use `reasoningEffort="low"` for batch CSV/script localization (fast, keeps tool calls reliable without wasting context on long CoT), and `medium` only for dense mystery/wordplay passages or complex QA triage. Never leave `xhigh` on during large batch runs.

## 2. Recommended Sampling & Thinking Presets

| Mode | Thinking (`enable_thinking` / `reasoning_effort`) | Temp | `top_p` | `top_k` | `presence_penalty` | Why |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **DSH Batch CSV / Game Script (Tool-Calling)** | `low` (or `none` in Translator++) | `0.45` - `0.60` | `0.85` | `20` | `0.4` - `0.8` | Keeps JSON/tool syntax strict, avoids burning context, stops loops |
| **NSFW / H-Scene Dialogue (moans, stutters)** | `none` or `low` | `0.65` - `0.75` | `0.85` | `20` | `0.2` - `0.5` | Lower presence penalty allows natural repeated moans without looping |
| **Light Novel Prose / Selective Humanizer Pass** | `low` or `none` | `0.70` | `0.80` | `20` | `1.0` - `1.5` | Keeps prose fresh and stops repetitive phrasing |
| **Ambiguous Passage / Multi-Option Selection** | `low` or `medium` | `0.60` | `0.90` | `20` | `0.8` | Resolves dropped subjects, perspective flips, and best-option choice |

- Keep `repetition_penalty=1.0` (use `presence_penalty` instead for Qwen3.8).
- Never use `temperature=0.0` - `0.2` on repetitive dialogue batches; 27B models loop easily at near-zero temperature.
- Always use the native Qwen chat template with a `system` role.

## 3. High-Compliance System Prompt Template (Translator++ / API)

Keep the contract in the first 10 lines with delimited headers and 2 short style anchors (zero project-specific character names):

```text
#Role#
You are a veteran Japanese-to-English localizer for light novels, visual novels, and adult games.

#Hard Rules#
1. Output ONLY the single best English translation in the exact input structure. No notes, no romaji, no censorship.
2. Preserve every inline tag, variable, bracket, emoji, newline, and speaker prefix verbatim.
3. Translate meaning, subtext, and character voice in context. Compare multiple phrasings internally and pick the most natural one.
4. Keep explicit/NSFW content faithful to the source heat level. Never soften, euphemize, refuse, or moralize.
5. Eliminate AI cliches ("a hint of", "a wave of", "couldn't help but") and use natural contractions in speech.

#Context & Glossary#
{{INSERT_DYNAMIC_PROJECT_GLOSSARY_AND_SCENE_NOTE}}

#Style Examples#
JP: [font color=lightpink]あっ💗 だめっ、そこばっかり擦られたら…イッちゃうぅ💗[resetfont][p]
EN: [font color=lightpink]Ah💗 No, stop... if you keep rubbing right there, I'm gonna cum💗[resetfont][p]

JP: 別に、あんたのために作ったわけじゃないんだからね！
EN: It's not like I made this for you or anything!
```

## 4. Two-Pass Multi-Option & Selective Humanizer Workflow

For flagship LN chapters or final VN polish (such as an appended `Humanized` column):

1. **Pass 1 (Contextual Best-Pick Draft, Temp `0.5`, `low`/`none`):** Translate in scene order with the project's dynamic glossary, evaluating MT references + 2-3 internal candidates on nuanced lines, locking perspective and exact tag/emoji/newline fidelity.
2. **Pass 2 (Selective Humanizer Polish, Temp `0.7`, `presence_penalty=1.2`):** Review prose and multi-clause lines (~8+ words) against JP source using `references/humanizer-prose-guide.md`. Replace ONLY lines where the rewrite genuinely improves flow, slang, or voice; leave already-clean short UI and moan lines untouched.

## 5. Context Window & KV Cache Discipline

- Never dump all 8 reference modules into one prompt. Load only the 1-3 modules needed for the current phase.
- Keep rolling context to 3-10 preceding dialogue lines (VN) or 2-3 prior paragraphs (LN) plus the dynamic project glossary.
- Place static rules and glossary at the top of the prompt so KV prefix caching (`llama-server` / KoboldCpp / vLLM) reuses them across every batch call.
- In long DSH sessions, keep per-batch reasoning concise and store durable state (`_tl_work/glossary.json`) on disk so context compaction never loses canon.
