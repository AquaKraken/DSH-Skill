---
name: dsh-skill-research
description: Research, create, and update DeepSeek Harness (DSH/Cordis) skills and cross-host agent skills (Claude Code, Codex, Cursor, Gemini CLI) — turning uncertain claims about DSH APIs, plugins, CLI, UI slots, or skill discovery into dated, tiered proof. Use whenever creating a new DSH skill (flat file, multi-file bundle, or script/eval-backed skill) or updating an existing skill with new evidence arriving via files, archives, videos, URLs, live probes, or direct corrections. Covers source authority tiers, live CLI & Creator mode (cordis_inspect) probes, disposable-profile tests, fault injection, session-log forensics, and DSH's 8,192-char compaction budget.
metadata:
  version: "2.0.0"
  updated: "2026-12-05"
  dsh-baseline: "0.2.2-rc.5 (master: 0.2.3-alpha.3)"
---

# DSH Skill Research Methodology

DSH is an active developer preview. No single source stays accurate for long — not official docs, not tutorials, not plugin READMEs, not this skill. What stays durable is a **repeatable procedure for turning an uncertain claim into dated evidence of known strength**, whether researching, authoring, or updating a skill.

**Mission:** turn uncertain DSH knowledge into a reusable skill (or an honest update to an existing one) without laundering a guess into an instruction.

## Complexity levels (`references/skill-complexity-levels.md`)

Pick the smallest shape the task actually needs:
1. **Level 1 — Single flat file (`<name>.md`):** narrow, stable, low-depth procedure (≤ 8,192 chars).
2. **Level 2 — Multi-file bundle (`SKILL.md` + `references/` + optional `assets/`):** progressive disclosure where `SKILL.md` is a lean router and every `.md` file stays **≤ 8,192 chars** (DSH's `compaction-tool-result-pruner` threshold — files above 8,192 chars lose their middle on compaction).
3. **Level 3 — Complex skill (`scripts/` + `evals/evals.json`):** adds reusable helper scripts and a pass/fail evaluation harness (`with_skill` vs baseline benchmarking + iteration history).

For updating an existing skill, follow `references/updating-an-existing-skill.md`.

## End-to-end workflow

```text
USER GOAL (new skill, or update <target> with <new data>)
  -> ATOMIC RESEARCH QUESTIONS (references/evidence-and-proof.md §2)
  -> SOURCE MAP, ranked by authority (references/evidence-and-proof.md §3)
  -> CLAIM / EVIDENCE LEDGER (references/safety-and-persistence.md §2)
  -> MULTI-METHOD EVIDENCE GATHERING (references/research-methods.md A–J)
  -> TARGETED PROBES (CLI, Creator mode cordis_inspect, disposable profile, fault injection)
  -> CONTRADICTION CHECK (resolve by tier, never by tone)
  -> AUTHOR (new: skill-complexity-levels.md) OR UPDATE (updating-an-existing-skill.md)
  -> VALIDATE (structure, <= 8,192-char budget, execution, drift test — authoring-and-validating-skills.md §3)
  -> PERSIST PROVENANCE + RE-VERIFICATION TRIGGERS
```

## Core rule: claim ≠ proof

Use exact evidence labels in both working notes and produced skills:
- **Claim** — stated by someone; never an instruction on its own.
- **Documented fact** — stated in current official documentation.
- **Source fact** — directly visible in current DSH source, `.d.ts` types, or config.
- **Observed behavior** — reproduced live on a real environment.
- **End-to-end proof** — full user/system path reproduced (not just HTTP 200 or `--dump-config`).
- **Independently corroborated** — confirmed by a second unrelated source or probe.
- **Unresolved** — conflicting, incomplete, or unreproduced.

**Never rewrite an unresolved item as a confident instruction, and never let an update silently overwrite higher-tier evidence with a lower-tier claim just because it is newer.**

## Before browsing, define the target

Write a 1-paragraph research target (trigger, user problem, DSH surface, target version, what counts as proof, out of scope) and break it into atomic falsifiable questions (`references/evidence-and-proof.md` §2). For updates, identify the target skill and state concretely what the new evidence is claimed to change.

## Load reference files lazily

Read `SKILL.md` first, then open only the specific reference file needed for the current step (each file stays under 8,192 chars):

- `references/evidence-and-proof.md` — claim/proof vocabulary, E0–E5 ladder, 9-tier authority hierarchy, date rule, `🟢`/`🟡` tags, contradiction resolution.
- `references/research-methods.md` — ten concrete methods (A–J): web research, raw source inspection, precedent search, live CLI & Creator mode (`cordis_inspect`), local checkout, disposable-profile 7-step ladder, E2E testing, fault injection, archive/session-log forensics (including RAR5 fallback), and video contact-sheet research.
- `references/skill-complexity-levels.md` — Levels 1–3, bundled scripts, and pass/fail evaluation harnesses.
- `references/updating-an-existing-skill.md` — locating targets, ingesting multi-format evidence, tier reconciliation, minimal honest edits, and re-validation.
- `references/authoring-and-validating-skills.md` — DSH-native vs cross-host skills, discovery roots, 8,192-char compaction budget, validation checks, and smallest-falsifying-test table.
- `references/safety-and-persistence.md` — vetting third-party plugins as executable host code and persisting research state across interruptions.
- `references/case-studies.md` — real worked case studies showing dead ends, contradictions, and archive forensics.

## Final deliverable checklist

1. Finished/updated `SKILL.md` (plus `references/`/`assets/`/`scripts/` as needed, all `.md` ≤ 8,192 chars).
2. Source/provenance map (sources, tiers, date).
3. Claim/evidence ledger (strength E0–E5 + status per atomic question).
4. Verification/proof report (what was reproduced vs. only read).
5. Explicit unresolved items (never smoothed over).
6. Re-verification triggers (what should prompt a re-check).
7. Compact test prompt for a fresh model to validate the skill.
8. Rollback/recovery instructions for any mutating steps.
9. For updates: what changed, from what evidence, and why.
