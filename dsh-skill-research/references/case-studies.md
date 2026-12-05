# Case study: how `dsh-plugin-builder` was built and refined

A real research trail showing dead ends, contradictions, and why multi-method evidence discipline matters.

## 1. Archive forensics before guessing
A user uploaded an unexplained `.rar` archive ("O-Sound"). Opening it first revealed `session.v3.jsonl` transcripts and a 944-line agent handoff doc rather than plugin source — exposing real production bugs (silent error-state deletion, partial config wipe, shallow Windows `Copy-Item` asset loss, hoisted `pnpm` source-vs-installed drift) that seeded `case-study-lessons.md`.

## 2. Live registry check overturned a shortcut
Querying `registry.npmjs.org` dist-tags across the `@deepseek-ai/*` family showed most `dsh-*` `latest` tags lagging `next`, **except** `@deepseek-ai/cordis`, where `latest` was ahead of `next`. Repeating the E3 probe across every package prevented a buggy "always use `next`" rule and established the durable rule: check `dist-tags` per package.

## 3. Single video straddling two tiers
One screen-recorded tutorial showed `ctx.tools.add(...)` on an intro slide (tier 8 / E0) and `ctx.tools.register(...)` three minutes later in a real GitHub repo on screen (tier 5 / E2). Raw-fetching the repo and checking official docs (`docs/user/develop/basic/tool.md`) confirmed `ctx.tools.register(defineTool(...))`. The contradiction itself was documented as a worked example rather than silently hidden.

## 4. Splitting a competing draft into process vs. facts
When a second AI-authored draft arrived, it was split on two axes: its **process framework** (authority order, 4 test layers, Definition of Done, security checklist) was strong and version-agnostic and became `verification-and-engineering-discipline.md`; its **concrete version numbers** were treated as tier 6 claims and replaced via live registry queries.

## 5. Second unprompted archive uncovered DSH native skills & nesting bug
A second session-log archive revealed DSH's native skill loader (`$DSH_HOME/skills/`, `dsh-skill` / `dsh-tool-skill` / `dsh-skill-filesystem`, hot-loadable) — plus a real failure caused by extracting a zip into a **double-nested folder** (`<name>/<name>/SKILL.md`), which DSH's non-recursive discovery ignores.

## 6. Independent convergence (E5) & honest environment limits
A separate unattributed draft independently converged on atomic research questions, tiered authority with dates, and artifact validation — corroborating the methodology itself. That draft also modeled honest gap reporting by flagging an unfetchable video URL as an unresolved lead rather than inventing its contents.
