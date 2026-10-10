# Authoring and validating skills

## 1. Two separate "skill" concepts — do not conflate them

Research into "how DSH skills work" can turn up two genuinely different systems. Confusing them
produces a Skill that's correctly written for the wrong consumer:

| | **A Claude Skill** | **A DSH-native skill** |
|---|---|---|
| Read by | Claude (this environment) | DSH's own agent runtime |
| Lives at | This environment's skill directories (e.g. `/mnt/skills/...`, or wherever a given Claude surface persists skills) | `$DSH_HOME/skills/` — confirmed real path, e.g. `C:\Users\<user>\.dsh\skills\` |
| Loaded by | Claude's own skill-discovery mechanism | Real DSH plugins observed doing this job: `dsh-skill`, `dsh-tool-skill`, `dsh-skill-filesystem` (session-log-confirmed — see `research-methods.md` §I) |
| Layout | `<name>/SKILL.md` plus optional `references/`/`assets/` — validated with this environment's `skill-creator` tooling (§2 below) | Either `<name>/SKILL.md` or a flat `<name>.md` under a configured skill root |
| Frontmatter | `name` and `description` are what this environment's tooling actually validates; treat additional fields as inert unless the specific consumer is confirmed to read them | `name` and `description` required; DSH is also reported to support `whenToUse`, `metadata`, `disable-model-invocation`, and `user-invocable` — confirm against the exact installed DSH version before relying on any of these, since frontmatter schemas are exactly the kind of surface that drifts across a fast-moving dev preview |
| A **Cordis plugin** is neither of these | — | A plugin is executable composition (code that runs); a skill (either kind) is instructional content (text a model reads). `dsh-plugin-builder` is about the former; this skill is mostly about producing the latter, but the research method applies to researching either |

Before authoring, confirm which one is actually wanted — "make a skill for building DSH plugins,
for me [Claude] to use" is a Claude Skill about a Cordis plugin; "make a skill DSH's own agent
can load and use" is a DSH-native skill, authored to *that* system's rules, and validated against
*that* system's actual discovery behavior, not this environment's `skill-creator` tooling.

Don't assume every nested reference/asset directory is auto-discovered by either system — verify
the active provider's actual rules (a live probe per `research-methods.md` §F/§D) before
packaging a layout more elaborate than a bare `SKILL.md`.

## 2. Authoring and packaging a Claude Skill (this environment)

Standard layout: `<name>/SKILL.md` (frontmatter: `name`, `description` — keep the description
concrete about triggers, per this environment's own skill-creator guidance) plus optional
`references/*.md` for depth and `assets/` for templates/scripts. Validate and package with the
`skill-creator` skill's own scripts:

```sh
python3 /mnt/skills/examples/skill-creator/scripts/quick_validate.py /path/to/my-skill

# package_skill.py has a real import quirk: it imports its sibling module as
# `from scripts.quick_validate import ...`, which only resolves if the
# skill-creator directory itself is on PYTHONPATH — run it like this:
mkdir -p /path/to/output && cd /path/to/output && \
  PYTHONPATH=/mnt/skills/examples/skill-creator \
  python3 /mnt/skills/examples/skill-creator/scripts/package_skill.py /path/to/my-skill
```

Run from a writable working directory — the script writes its `.skill` (zip) output relative to
the current directory, and will fail with a read-only-filesystem error if invoked from inside the
(read-only) `/mnt/skills/examples/` tree itself.

## 3. Validating a finished Skill before calling it done

A Skill can be internally wrong even when every individual source behind it was correct —
validate the artifact itself, not just its inputs.

**Structure:** frontmatter parses; `name` is valid; the description actually explains the
trigger condition (not just the topic); every referenced file is reachable; there's no accidental
duplicate entry point.

**Instruction quality:** no circular instructions; no stale absolute path unless it's
intentionally user-specific; no contradictory commands; no "always" rule where the evidence only
actually supports a version-specific case; every risky/destructive action has a stated
stop/recovery condition.

**Execution quality:** have a fresh model actually use the Skill on a small test task, and
observe whether it finds the current target version, builds a research plan, verifies uncertain
APIs rather than assuming them, records evidence, performs a live probe when one is available,
avoids unsupported assumptions, and produces a reusable procedure rather than a one-off answer.

**Drift test:** change one nonessential fact in the target environment, or point the Skill at a
newer DSH snapshot, and check whether it tells the model to re-check rather than blindly repeating
old commands. A Skill that fails this test has baked in facts as if they were the method — the
whole point of the date rule and the tiering discipline (`evidence-and-proof.md`) is to make this
test passable.

## 4. Proof checklist — the smallest test that falsifies each common claim

| Claim | Smallest falsifying test |
|---|---|
| "This API exists." | A source/type import, or a minimal compile test. |
| "This plugin loads." | A real profile boot plus log/registry evidence (`research-methods.md` §F, rungs 1–5). |
| "This tool works." | An actual model/tool invocation, or a direct tool call plus its output. |
| "This UI appears." | Real browser verification — an API response is not sufficient (§G). |
| "This package installs." | An isolated profile install plus an actual boot (§F, rungs 1–4). |
| "This cleanup works." | Disable/unload, then inspect the process/file/listener state directly. |
| "This error is handled." | Controlled fault injection (§H) plus an observed, user-visible error. |
| "This setting persists." | Change it → restart → read it back. |
| "This install command is correct." | Run it in a disposable profile and verify the resulting manifest/layer/boot state, not just that the command exited zero. |

The best test is not the most elaborate one — it's the one that can directly falsify the specific
claim, and no more.
