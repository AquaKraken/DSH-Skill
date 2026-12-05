# Authoring and validating skills (updated 2026-12-05)

## 1. DSH-native skills vs. other agent hosts

A **skill** is instructional Markdown text an agent reads; a **Cordis plugin** is executable code that runs in the host/browser runtime. Never conflate them.

DSH discovers skills via `ctx.skills` (`dsh-skill` / `dsh-tool-skill` / `dsh-skill-filesystem`). **Discovery is non-recursive (`**/SKILL.md` is unsupported)** — never ship double-nested folders like `<name>/<name>/SKILL.md`.

### DSH local discovery roots (highest precedence first, verified 2026-12-05)
1. Project: `<repo>/.dsh/skills/` and `<repo>/.agents/skills/` (a single `.agents/skills/` copy serves both DSH and Codex)
2. User: `$DSH_HOME/skills/` (default `~/.dsh/skills/`) and `~/.agents/skills/`

Each root accepts either a directory bundle (`<name>/SKILL.md` + `references/` + `assets/`) or a flat file (`<name>.md`).

### Cross-host frontmatter compatibility
- **Required everywhere:** `name` (kebab-case `^[a-z0-9]+(?:-[a-z0-9]+)*$`, **must match the folder name** so Claude Code / DSH resolve it cleanly) and `description` (1–2 concrete sentences naming what the skill does **and** trigger phrases in the user's own words).
- **Optional/host-specific fields:** `metadata` (`version`, `updated`, `dsh-baseline`, `upstream`), `license`, and DSH-reported fields (`whenToUse`, `disable-model-invocation`, `user-invocable`). Hosts that do not use extra fields ignore them; confirm DSH-specific flags against your live install (`dsh-skill-hub` also surfaces frontmatter diagnostics in the Web UI).

## 2. Compaction reading budget (DSH hard design rule, verified 2026-12-05)

DSH's `compaction-tool-result-pruner` (`packages/compaction/compaction-tool-result-pruner/src/types.ts`) defaults to:
- `thresholdChars: 8192` (Unicode code points)
- `headChars: 4096`
- `tailChars: 1024`

Because a loaded skill or reference file enters context as a tool result, **any `SKILL.md` or `references/*.md` exceeding 8,192 characters loses its middle on context compaction**. Split large skills into a lean `SKILL.md` router plus focused `references/*.md` files, each strictly `≤ 8,192` chars.

## 3. Validating a finished skill before calling it done

Validate the artifact itself, not just its sources:

1. **Structure & budget:**
   - Valid YAML frontmatter; `name` matches folder name and kebab-case regex; `description` states clear triggers.
   - No double-nested `<name>/<name>/SKILL.md` directory.
   - Every `SKILL.md` and `references/*.md` is **≤ 8,192 Unicode code points**.
   - Every referenced relative path exists on disk, and zero orphan files sit unreferenced in `references/`.
   - Quick Python check:
     ```sh
     python3 -c "import pathlib; [print(len(p.read_text()), p) for p in pathlib.Path('my-skill').rglob('*.md') if len(p.read_text()) > 8192]"
     ```
2. **Instruction quality:** no circular instructions, no stale machine-specific paths, no contradictory commands, no "always" rules where evidence is version-specific, explicit rollback/stop conditions for mutating steps.
3. **Execution quality:** test with a fresh model on a realistic prompt — verify it checks the live version, loads only needed references, verifies uncertain APIs, and produces reusable output.
4. **Drift test:** point the skill at a newer DSH snapshot and verify it instructs the model to re-probe rather than blindly repeating old pins or commands.

## 4. Proof checklist — smallest test that falsifies each claim

| Claim | Smallest falsifying test |
|---|---|
| "This API exists." | Source/type import or minimal `tsc --noEmit` compile check. |
| "This plugin loads." | Disposable profile boot + log/registry check (`research-methods.md` §F, rungs 1–5). |
| "This tool works." | Actual tool invocation and inspected output (`defineTool` + `render`). |
| "This UI appears." | Real browser verification — an HTTP 200 or API test is not enough (§G). |
| "This package installs." | Clean disposable profile `dsh plugin add` + boot (§F, rungs 1–4). |
| "This cleanup works." | Unload/disable, then inspect process/file/listener state directly. |
| "This error is handled." | Controlled fault injection (§H) + observed user-visible error. |
| "This setting persists." | Change -> restart -> read back (plus confirm unrelated fields survived). |
| "This skill loads in DSH." | Drop into `$DSH_HOME/skills/<name>/`, reload session, confirm it appears in `ctx.skills` / `dsh-skill-hub`. |
