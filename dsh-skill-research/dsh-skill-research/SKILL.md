---
name: dsh-skill-research
description: Research, create, and update Claude Skills or DSH-native skills about DeepSeek Harness (DSH/Cordis) — or turn any claim about DSH's APIs, plugins, CLI, or behavior into actual proof rather than a guess. Use for any task whose output is a new or updated DSH-related Skill, at any complexity — a single flat instruction file, a multi-file reference bundle, or a complex skill with bundled scripts and a real pass/fail evaluation harness — and whenever an existing target skill needs updating with new information arriving by any means (an uploaded file, a video, a pasted claim, a URL, a live probe result, a direct correction). Covers evidence-driven web/source research, live DSH probes, disposable-profile experiments, fault injection, claim/evidence ledgers, contradiction handling, mining a DSH session-log archive for ground truth, and proof-backed authoring of both a Claude Skill and DSH's own native skill format. Treat current DSH source and live behavior as authoritative over any tutorial, including this one.
---

# DSH Skill Research Methodology

DSH is an active developer preview. No single source about it stays accurate for long — not the
official docs, not a community tutorial, not a real plugin's own README, not this skill. The
discipline that matters isn't memorizing current facts; it's a **repeatable procedure for turning
an uncertain claim into evidence with a known strength**, and for using that same evidence
discipline whether you're researching, creating, or updating a skill.

**Mission:** turn uncertain DSH knowledge into a reusable skill — or a verified answer, or a
correction to something already written — without laundering a guess into an instruction. This is
a general-purpose method, not a fixed recipe or a one-off story about how one particular skill
got built: it applies to a Cordis plugin API, a CLI flag, a UI slot, DSH's own skill-loading
mechanism, or the research process itself, and it applies equally to writing something new and to
revising something that already exists.

## What this skill can produce

Three complexity levels, detailed in `references/skill-complexity-levels.md` — pick the smallest
one the task actually needs, don't default to the largest:

1. **A single flat instruction file** (`<name>.md`) — for a narrow, stable, low-depth procedure.
2. **A multi-file skill bundle** (`SKILL.md` + `references/` + optional `assets/`) — for
   anything with real depth, using progressive disclosure so the entry point stays lean.
3. **A complex skill** with bundled scripts and, where it matters, a genuine pass/fail evaluation
   harness — real test cases, graded expectations with cited evidence, with-skill-vs-baseline
   benchmarking, and version-over-version iteration tracking. This environment's own
   `skill-creator` toolkit already implements this end to end; §3 of that reference file explains
   how to use it rather than reinventing it.

And this skill updates an existing target rather than only creating new ones —
`references/updating-an-existing-skill.md` covers identifying the target, ingesting new
information regardless of how it arrives, reconciling it against what's already documented, and
re-validating before calling the update done.

## The workflow, end to end

```
USER GOAL  (new skill, or: update <target skill> with <new data>)
   |
   v
ATOMIC RESEARCH QUESTIONS  (references/evidence-and-proof.md §2)
   |
   v
SOURCE MAP, ranked by authority  (references/evidence-and-proof.md §3)
   |
   v
CLAIM / EVIDENCE LEDGER  (one row per atomic question — references/safety-and-persistence.md §2)
   |
   v
GATHER EVIDENCE BY MULTIPLE METHODS  (references/research-methods.md — methods A through J)
   |
   v
TARGETED PROBES AND REPRODUCTION  (CLI probe, disposable profile, end-to-end test, fault injection)
   |
   v
CONTRADICTION CHECK  (references/evidence-and-proof.md §5 — resolve by tier, not by tone)
   |
   +--> NEW SKILL: pick a complexity level (references/skill-complexity-levels.md), write it,
   |    deep evidence in references/, repeatability in assets/ or scripts/
   |
   +--> EXISTING SKILL: load it fully, reconcile new evidence against current claims,
   |    apply the smallest honest edit (references/updating-an-existing-skill.md)
   |
   v
VALIDATE  (references/authoring-and-validating-skills.md §3 — structure, instruction quality, execution, drift)
   |
   v
PERSIST PROVENANCE + RE-VERIFICATION TRIGGERS
```

## Core rule: claim ≠ proof

Use these distinctions throughout — in research, in creation, and in every update:

- **Claim** — something someone says is true.
- **Documented fact** — stated by official/current documentation.
- **Source fact** — visible in the current DSH source, types, or configuration.
- **Observed behavior** — reproduced on a real environment.
- **End-to-end proof** — a user-visible or system-visible behavior reproduced from input through
  the relevant DSH path, not just an API response.
- **Independently corroborated fact** — supported by a second, unrelated source or a second
  implementation/probe.
- **Unresolved** — evidence conflicts, is incomplete, or couldn't be reproduced.

**Never rewrite an unresolved item as a confident instruction merely to make the skill read
cleaner — and never let an update silently overwrite a well-evidenced claim with a
lower-tier one just because it's newer.** Full evidence-strength ladder (E0 anecdote through E5
independent cross-check) and the source-authority hierarchy are in
`references/evidence-and-proof.md`.

## Before browsing anything, define the target

For a new skill: write a one-paragraph research target (name/trigger, user problem, DSH surface
involved, target version, what must be verified vs. may stay conceptual, what counts as proof,
what's out of scope) and break it into atomic, falsifiable questions — see
`references/evidence-and-proof.md` §2 for the template. For an update: identify the target skill
and state, just as concretely, what the new data is claimed to change.

## Load reference files lazily

Read `SKILL.md` first — it's enough to scope the task (new skill vs. update, which complexity
level, which methods likely apply) and decide which specific reference file below actually
matters for it. Open only that file, only when the step that needs it is actually reached.
Reading all seven reference files before starting is not thoroughness, it's wasted context — a
task that only needs a version-pinning check never needs to open `case-studies.md`, and a task
that's purely an update never needs `skill-complexity-levels.md`. Load each file once per task,
not once per mention of its topic.

## Reference files

- `references/evidence-and-proof.md` — the claim/proof taxonomy, the E0–E5 evidence-strength
  ladder, the 9-level source-authority hierarchy with the date rule, and worked examples of
  resolving real contradictions between tiers.
- `references/research-methods.md` — ten concrete methods (A through J): official web research,
  direct source/repo inspection, precedent search, live CLI probing, local source checkout,
  disposable-profile experiments, end-to-end behavioral testing, controlled fault injection,
  archive/session-log forensics, and video research — with real, tested commands for each.
- `references/skill-complexity-levels.md` — the three complexity levels in depth, including how
  to actually use this environment's real pass/fail evaluation harness (`evals.json` → graded
  expectations → benchmarking → iteration tracking) for a skill that needs one.
- `references/updating-an-existing-skill.md` — the update workflow: locating a target, ingesting
  new data arriving by any means, reconciling it against existing claims, applying the smallest
  honest edit, and re-validating.
- `references/authoring-and-validating-skills.md` — the two separate "skill" concepts this
  research can produce (a Claude Skill vs. DSH's own native skill format), how to author and
  package each, how to validate a finished skill (structure / instruction quality / execution
  quality / a drift test), and a proof checklist mapping common claim types to their smallest
  falsifying test.
- `references/safety-and-persistence.md` — treating third-party DSH plugins as executable host
  code before recommending them, and persisting research state so a multi-turn task survives an
  interruption without repeating destructive steps.
- `references/case-studies.md` — two independent, real accounts of this methodology producing a
  working skill, used as worked examples throughout the other reference files.

## Final deliverable checklist

Whether creating or updating, the complete deliverable is more than the `SKILL.md` file:

1. the finished/updated `SKILL.md` (and its `references/`/`assets/`/`scripts/` as needed),
2. a source/provenance map (what was consulted, at what tier, when),
3. a claim/evidence ledger (one row per atomic question, with its strength and status),
4. a verification/proof report (what was actually reproduced vs. read),
5. explicit unresolved items — never silently smoothed over,
6. re-verification triggers (what would make a reader distrust this and re-check),
7. a compact test prompt a fresh model could use to validate the skill itself,
8. rollback/recovery instructions for anything the work can mutate,
9. for an update specifically: what changed, from what evidence, and why — not just that it did.

Don't call the work "verified" when only a search result or a code read supports it.
