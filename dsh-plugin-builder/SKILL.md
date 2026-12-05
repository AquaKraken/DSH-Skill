---
name: dsh-plugin-builder
description: Build, extend, debug, package, and publish plugins for DeepSeek Harness (DSH) — DeepSeek's open-source, Cordis-based "everything is a plugin" agent framework. Use whenever the user wants to write a new DSH plugin (model-callable tool, event/lifecycle observer, Web UI panel, or MCP bridge), extend or fix an existing dual-half plugin (voice/audio/notification), work with Creator mode (cordis_inspect / plugin_manager), debug loading or config persistence, wire cordis.patch.yml, or publish to npm and community catalogs. Trigger even on short cues like "dsh plugin", "cordis plugin", "add this to my DSH web profile", or specific plugin names (dsh-osound, O-Sound, compMCP).
metadata:
  version: "2.0.0"
  updated: "2026-12-05"
  dsh-baseline: "0.2.2-rc.5 (master: 0.2.3-alpha.3), cordis 4.1.0 (master: 4.2.0-alpha.2)"
---

# DSH Plugin Builder

DeepSeek Harness (`dsh`) has no privileged core — model adapters, tool registry, session log, sandbox, Web UI, compaction, and agent loop are all Cordis plugins. Adding a capability means mounting a plugin next to the ones DSH already runs.

**DSH is a fast-moving developer preview with compatibility-breaking changes.** Facts below are dated `2026-12-05` and tagged `🟢` (confirmed from official DSH source/docs or real published plugin source) or `🟡` (secondary/community source — re-verify before shipping). Always ground against the user's live install first (`§0`).

## §0 — Ground yourself against the live install first

Run these checks before writing code:

1. **Check actual installed versions & Node:**
   `node -v && npm ls -g @deepseek-ai/dsh 2>/dev/null || npm view @deepseek-ai/dsh dist-tags`
   *(DSH 0.2.2-rc.x requires Node.js ≥24.9 in recent builds; confirm against your target install's `engines`.)*
2. **Use Creator mode when running inside DSH Web:** DSH 0.2.x includes **Creator mode** with read-only runtime inspection (`cordis_inspect` for live Service methods, event modes, Client slots, mounted `packageDir`) and `plugin_manager` (install/enable/disable bundles with HMR `application: applied` vs `restart-required`).
3. **Read 1–2 installed plugins** in `$DSH_HOME/profiles/<name>/node_modules/` — an installed plugin pinned to the user's exact DSH release beats any tutorial.
4. **Inspect assembled config without booting:**
   `npx @deepseek-ai/dsh --profile <name> --dump-config`
   Use this constantly and after every change. If disk/registry evidence contradicts `references/`, trust disk/registry.

## §1 — Choose your plugin shape

| Goal | Shape | Read lazily |
|---|---|---|
| Model-callable capability (search, local binary, API, file op) | **Tool plugin** (`defineTool`) | `references/architecture.md` §2 |
| Observe/intercept lifecycle without model calls (chime, logger, policy veto) | **Event/lifecycle plugin** | `references/architecture.md` §3 |
| Browser UI (settings card, sidebar action, floating overlay, composer control) | **Web UI dual-half plugin** | `references/architecture.md` §4, `references/webui-client-patterns.md` |
| Bridge DSH to an external tool ecosystem (MCP stdio/HTTP + `ui://` views) | **MCP bridge (strict boundary)** | `references/architecture.md` §4 |

Real plugins often combine shapes (e.g., voice plugin = Web UI panel + host STT/TTS subprocesses). Compose them instead of forcing one shape.

## §2 — Scaffold, build, install, verify

```sh
# 1. Scaffold (resolves current working dependency versions automatically)
npx create-dsh-plugin my-plugin -t tool --yes --verify   # -t tool | events | webui

# 2. Build
cd my-plugin && pnpm install && pnpm run build

# 3. Install into a profile (run from PARENT dir if using a relative path)
cd .. && npx @deepseek-ai/dsh plugin --profile web add ./my-plugin

# 4. Verify config assembly without booting
npx @deepseek-ai/dsh --profile web --dump-config | grep my-plugin

# 5. Boot and confirm logs + Ctrl-C disposer cleanup
npx @deepseek-ai/dsh web   # Web UI at http://127.0.0.1:3080; pass --no-open if headless/SSH
```

- Install Web UI plugins into `--profile web` (`~/.dsh/profiles/web` or `$DSH_HOME/profiles/web`); fresh non-web profiles are headless.
- Without a model API key, you can still prove config assembly, tool/event registration, lifecycle disposal, and host↔browser RPC round-trips.

## §3 — Core invariants (do not break these)

- **Every contribution is a reversible effect:** wrap `ctx.tools.register(defineTool(...))`, `ctx.slots.register(...)`, `ctx.connection.rpc.handle(...)`, timers, and subprocesses in `ctx.effect(() => ..., 'debug label')`. Read `references/design-principles.md` before writing `apply()`.
- **Standard Schema for `Config`:** never export a plain object as `Config`; Cordis requires a Standard Schema validator (use `@deepseek-ai/schemastery` `Schema.object(...)`).
- **Compaction pruner budget (8,192 chars):** DSH's `compaction-tool-result-pruner` defaults to `thresholdChars: 8192` (`headChars: 4096`, `tailChars: 1024`). Keep tool `render()` outputs and any bundled `SKILL.md` / reference files concise (`≤ 8,192` chars) so critical middle content is not pruned during context compaction.

## §4 — Load reference files lazily

Open only the reference file needed for your current step (all files stay under DSH's 8,192-char compaction budget):

- `references/architecture.md` — Cordis primitives, `defineTool` canonical contract, event modes, dual-half & MCP-bridge security boundary, lifecycle states.
- `references/design-principles.md` — Hot-reload/uninstall invariants and concrete real-world anti-patterns.
- `references/webui-client-patterns.md` — Browser-half `ClientContext`, `ctx.slots.inject/register`, loopback `ctx.connection.rpc`, streaming chunk-handoff, `@deepseek-ai/schemastery`, CSS `--dsw-*` tokens.
- `references/distribution.md` — `package.json` `dsh` field, `cordis.patch.yml`, `2026-12-05` version snapshot, pnpm/hoisted-linker gotchas, OIDC Trusted Publishing, and community catalogs.
- `references/verification-and-engineering-discipline.md` — Source authority order, no-fabrication gate, 4 testing layers, error-path/config/process discipline, security checklist, Definition of Done.
- `references/case-study-lessons.md` — Lessons from real notification, local voice (STT/TTS), and production MCP-bridge plugins.

## §5 — `assets/templates/`

Copy-and-customize starters for `tool-plugin/`, `event-plugin/`, and `webui-panel-plugin/` (with `package.json`, `cordis.patch.yml`, `tsconfig.json`, and `tsconfig.types.json`). Prefer `npx create-dsh-plugin` when online for automatic version resolution; use these templates offline or as readable shape references.
