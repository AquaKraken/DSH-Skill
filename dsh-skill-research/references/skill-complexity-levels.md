# Skill complexity levels — pick the smallest one that fits

Not every skill needs the same shape. Producing a full multi-file bundle with an evaluation
harness for a two-paragraph procedure is as wrong as cramming a script-dependent, benchmarked
skill into one flat file. Pick the level the task actually needs.

## Level 1 — a single flat instruction file

Just `<name>.md`: frontmatter (`name`, `description`) plus body instructions, nothing else. No
`references/`, no `assets/`, no scripts.

**When:** a narrow, stable, low-depth procedure — something that fits comfortably in one file
without bloating the context every time it loads, and has no need for bundled scripts or
automated grading. A single-purpose checklist or a short, rarely-changing convention is a Level 1
skill; forcing it into a folder with an empty `references/` directory adds ceremony without value.

**Confirmed real precedent:** DSH's own native skill system explicitly supports exactly this flat
form (`<name>.md` directly under a configured skill root, as an alternative to `<name>/SKILL.md`)
— see `authoring-and-validating-skills.md` §1. This isn't a lesser or informal option; it's a
first-class shape in both skill systems this research covers.

## Level 2 — a multi-file skill bundle

`SKILL.md` (the entry point, kept lean) plus `references/*.md` for depth loaded on demand, plus
optional `assets/` for templates, data files, or boilerplate to copy. This is **progressive
disclosure**: the entry point should carry only what's needed on every use — a decision tree, a
short core procedure, pointers into the references — while anything detailed, anything that's
"read this only if you're doing X specifically," lives in a reference file that gets pulled in
only when that specific task needs it. A SKILL.md that tries to inline everything defeats the
point of splitting it up at all.

**When:** the topic has real depth — multiple sub-procedures, enough reference material that
inlining it would make the entry point unwieldy to scan, or content that only a fraction of
invocations will actually need. Both `dsh-plugin-builder` and this skill are real, working
examples of this level: a concise `SKILL.md` decision tree, five-to-six reference files each
scoped to one concern, loaded only when that concern is actually in play.

Packaging mechanics (validation, the `.skill` zip format) are in
`authoring-and-validating-skills.md` §2 — they apply to Level 2 and Level 3 alike.

## Level 3 — a complex skill: bundled scripts and a pass/fail evaluation harness

Adds two things on top of Level 2:

**Bundled scripts (`scripts/`).** If, while testing a skill, every test case independently leads
to writing the same helper code — a `create_docx.py`, a `build_chart.py`, a validation script —
that's a signal to write it once, put it in `scripts/`, and have the skill call it. This turns a
repeated improvisation into a reliable, reusable tool and saves every future invocation from
reinventing it.

**An evaluation harness — real pass/fail rating, not a metaphor.** This environment's own
`skill-creator` toolkit ships a complete, working version of exactly this, worth using directly
rather than reinventing:

1. **Define test cases** in `evals/evals.json` — one entry per realistic prompt, with `id`,
   `prompt`, `expected_output`, optional input `files`, and a list of `expectations` (objectively
   verifiable statements — reserve purely subjective judgment, like writing style, for human
   qualitative review instead of forcing it into an assertion).
2. **Run each test case twice** — once with the skill available, once without (the baseline) —
   and save outputs to a workspace directory, organized by iteration and by eval.
3. **Grade each run.** A grader reads the execution transcript and the output files and judges
   each expectation PASS or FAIL with cited evidence, per `agents/grader.md`'s process (find
   evidence → judge whether it reflects genuine task completion, not just surface compliance →
   cite it). Output is `grading.json`, and **the field names must match exactly** — `text`,
   `passed`, `evidence` per expectation — because the viewer that renders results depends on
   those exact names, not close variants. This is a concrete, load-bearing instance of a general
   rule: a schema a tool consumes is a contract, not a suggestion.
4. **Aggregate across runs** into `benchmark.json`/`benchmark.md` — pass rate, time, and token
   usage per configuration (`with_skill` vs `without_skill`), with mean, stddev, and the delta
   between them:
   ```sh
   python -m scripts.aggregate_benchmark <workspace>/iteration-N --skill-name <name>
   ```
5. **Iterate.** Apply improvements, rerun into `iteration-<N+1>/`, and track version-over-version
   progress in `history.json` (pass rate and a `won`/`lost`/`tie` verdict per version against its
   parent) — this is what turns "I improved the skill" into a falsifiable claim instead of a
   feeling.
6. **Optionally, a blind A/B comparison** for a more rigorous "is the new version actually
   better" judgment: give two versions' outputs to an independent comparator with no indication
   of which is which, let it judge quality against a rubric, then have an analyzer explain why
   the winner won (`agents/comparator.md`, `agents/analyzer.md` → `comparison.json`/
   `analysis.json`). Optional — most skills don't need this; a human review pass over the
   qualitative outputs is usually sufficient.

**When:** a skill mature or important enough that "does this actually work, and is the new
version actually better" needs to be a testable claim rather than an impression — this is the
mechanism for exactly the "rate task success or failure" capability a complex skill might need,
already built and tested in this environment rather than something to invent from scratch.

## Other complex shapes worth naming

Not every complex skill needs a full eval harness specifically. Other legitimate complexity:

- **Branching/decision-tree instructions** — a skill whose right procedure genuinely depends on
  which of several situations applies (this skill's own top-level workflow diagram is an example
  of making that branching explicit rather than burying it in prose).
- **A skill that can mutate live state** — installs something, changes a config, runs a
  destructive command. This needs the persistence/interruption-recovery discipline in
  `safety-and-persistence.md`, and a documented rollback path, regardless of whether it also has
  an eval harness.
- **A skill that wraps or depends on another skill or external tool** — `dsh-plugin-builder`
  depending on this skill's methodology, and this skill depending on `skill-creator`'s own
  scripts, are both examples: complexity can come from composition, not just from one skill's own
  internal structure.
