---
name: dsh-plugin-builder
description: Build, extend, debug, package, and publish plugins for DeepSeek Harness (DSH) — DeepSeek's open-source, Cordis-based "everything is a plugin" agent framework. Use this whenever the user wants to write a new DSH plugin (a model-callable tool, an event/lifecycle observer, a Web UI panel, or an MCP bridge), extend or fix an existing one (including host+browser "dual-half" plugins like voice/audio/notification plugins), figure out why a plugin won't load or its config won't stick, wire it into a profile via cordis.patch.yml, or submit it to the dsh-suite catalog. Trigger this even if the user just says "dsh plugin", "cordis plugin", "add this to my DSH web profile", or names a specific DSH plugin project (O-Sound, dsh-osound, compMCP, etc.) without spelling out which of these steps they need.
---

# DSH Plugin Builder

DeepSeek Harness (`dsh`) has no privileged core — the model adapter, the tool registry, the
session log, the sandbox, the web UI, and the agent loop itself are all Cordis plugins. The
only way to add a capability is to mount a plugin next to the ones DSH already runs. That is
the whole mental model; everything below is detail on top of it.

**DSH is an active developer preview and ships compatibility-breaking changes often.** This
skill was assembled by cross-checking three evidence tiers against each other: a community
tutorial book, a real currently-published production plugin's source, and a live registry
query — and even across those, facts disagreed (see §0). Treat every concrete fact in this
skill, however confidently it's stated, the same way: as dated evidence to re-check, not as a
permanent contract. `references/verification-and-engineering-discipline.md` is the operating
manual for how to keep building correctly as the ground shifts — read it once, it isn't
DSH-specific trivia, it's the discipline that makes everything else here durable.

## §0 — Ground yourself against the live install before writing code

Do this every time, not just once:

1. Find the real DSH package the user has: `npm ls -g @deepseek-ai/dsh 2>/dev/null || npm view @deepseek-ai/dsh dist-tags`, or check their profile's `node_modules/@deepseek-ai/`.
2. If other plugins are already installed, **read one or two of them** before designing yours — an installed reference plugin is more trustworthy than any tutorial, including this one, because it's pinned to the exact API the user is actually running.
3. Run `npx @deepseek-ai/dsh --profile <name> --dump-config` to see the assembled plugin tree without booting anything. This is the single most useful verification command in the whole toolchain — use it constantly, and again after every meaningful change.
4. If something in `references/` contradicts what you observe on disk or in the registry, trust what you observe. See `references/distribution.md` §3 for a live, dated example of exactly this kind of contradiction (a real published plugin pins an older dependency line than the registry's current pre-release tag — both are "correct," for different reasons, and only checking tells you which one applies to you).

## §1 — Decide which shape you need

| The user wants... | Shape | Read |
|---|---|---|
| The model to be able to call a new capability (search, hardware control, file conversion, an API call) | **Tool plugin** | `references/architecture.md` §2 |
| To observe or react to things happening in DSH without the model calling anything (a completion chime, a logger, a policy/veto on tool calls, a telemetry exporter) | **Event/lifecycle plugin** | `references/architecture.md` §3 |
| New browser-side UI — a settings card, a sidebar button, a floating panel, a composer control | **Web UI panel (dual-half) plugin** | `references/architecture.md` §4, `references/webui-client-patterns.md` |
| To bridge DSH to an external tool ecosystem, most concretely the Model Context Protocol | **MCP bridge (a dual-half plugin with a stricter security boundary)** | `references/architecture.md` §4 — fully worked from a real, published plugin |

Many real plugins combine shapes — e.g. a voice plugin is a Web UI panel (mic/speaker controls)
whose host half also runs local STT/TTS processes. Don't force a combined plugin into one shape;
compose them.

## §2 — Scaffold, build, install, verify

```sh
# 1. Scaffold (resolves current working dependency versions automatically)
npx create-dsh-plugin my-plugin -t tool --yes --verify   # -t tool | events | webui

# 2. Build
cd my-plugin && pnpm install && pnpm run build

# 3. Install into a PROFILE — from the plugin's PARENT directory, since a
#    relative path anchors to the invoking dir
cd .. && npx @deepseek-ai/dsh plugin --profile <profile-name> add ./my-plugin

# 4. Verify it actually landed, without booting anything
npx @deepseek-ai/dsh --profile <profile-name> --dump-config | grep my-plugin

# 5. Boot and watch your own log lines; Ctrl-C and confirm your disposer ran
npx @deepseek-ai/dsh <profile-name>
```

If the plugin needs to show up in the **Web UI**, install into the `web` profile specifically
(`--profile web`) — a fresh profile defaults to headless, with no browser UI at all. The Web UI
serves at `http://127.0.0.1:3080` by default; the profile lives at `~/.dsh/profiles/web` (or
`$DSH_HOME/profiles/web`).

If there's no model API key configured, you can still prove almost everything — config assembly,
tool registration, event firing, lifecycle, and (for a UI plugin) the RPC round-trip all work
before any model call happens. A credential error only at the final "model actually calls it"
step confirms everything upstream worked; it isn't a failure of your plugin.

## §3 — Design it right the first time

Read `references/design-principles.md` before writing `apply()`. It's short, and it's the single
highest-leverage thing in this skill: DSH's safety guarantee — that unloading a plugin completely
reverts everything it did — only holds if every registration goes through `ctx` as a reversible
effect. A plugin that reaches around `ctx` (a module-level variable, a bare `setInterval`, a side
effect performed before checking a dependency exists) breaks hot-reload and uninstall silently.
This is the most common way a "quick and dirty" DSH plugin rots.

## §4 — Package and distribute

`references/distribution.md` covers the `package.json` `dsh` field, `cordis.patch.yml`, the
profile-vs-bundle distinction, a live-verified (dated) snapshot of current package versions, the
version-pinning trap that bites almost every new plugin author, and a modern, tokenless
GitHub-Actions publishing path. Read it before publishing, and before telling a user their
plugin is "done" — pair it with the Definition of Done in
`references/verification-and-engineering-discipline.md` §11.

## §5 — Don't skip the discipline for anything you'll actually ship

`references/verification-and-engineering-discipline.md` covers the parts that separate a plugin
that *looks* finished from one that is: the authority order for resolving conflicting sources,
the no-fabrication gate for uncertain APIs, four testing layers, error-path/config/runtime
discipline, a security-review checklist, resilience rules for when your own work gets
interrupted mid-task, and a closing report format. None of it is DSH trivia — apply it to any
plugin, in any shape, at any DSH version.

## Load reference files lazily

`references/` and `assets/templates/` are loaded on demand, not upfront. Read `SKILL.md` first;
it's enough to decide which shape you're building and which single reference file that shape
actually needs right now. Open exactly that file when the task reaches the point that needs it —
don't read the whole `references/` folder "to be safe," and don't re-read a file you already
opened earlier in the same task. A task that never touches distribution, for instance, never
needs to open `distribution.md` at all. This keeps each turn's context spent on what the current
step actually requires instead of everything this skill knows.

## Reference files

- `references/architecture.md` — Cordis primitives (service / event / effect), the plugin
  lifecycle, and complete, evidence-tagged examples of all four plugin shapes, including a
  fully-worked real MCP-bridge example.
- `references/design-principles.md` — the design rules that keep a plugin safe to hot-reload
  and uninstall, plus the concrete anti-patterns that actually show up in real plugins.
- `references/distribution.md` — package.json shape, cordis.patch.yml, profile vs bundle, a
  dated live version snapshot, confirmed real install/publish commands, and modern CI publishing.
- `references/webui-client-patterns.md` — the browser half of a dual-half plugin: module/slot
  registration, the built-in host↔browser RPC bridge (the default mechanism — reach for it before
  hand-rolled polling), the chunk-handoff/job-queue patterns for genuine streaming, the
  `@deepseek-ai/schemastery` config pattern, and the CSS design-token system.
- `references/verification-and-engineering-discipline.md` — the source-authority order,
  no-fabrication gate, four testing layers, error-path/config/runtime discipline, security
  review, resilience rules, and Definition of Done. Apply this regardless of shape or version.
- `references/case-study-lessons.md` — three real plugins compared: a small single-purpose
  notification plugin (what "right-sized" looks like), a complex host+browser voice plugin
  (real bugs found and fixed — silent error-state deletion, config-patch data loss, a broken
  Windows asset install, source≠installed-copy drift), and a production-quality, tested,
  CI-published MCP-bridge plugin (the bar to match).

## assets/templates/

Copy-and-customize starting points for each shape (`tool-plugin/`, `event-plugin/`,
`webui-panel-plugin/`) with a working `package.json`, `cordis.patch.yml`, and source already
wired to the patterns in `references/` — including the RPC-bridge pattern in the webui template,
which doubles as a minimal starting point for an MCP-bridge-shaped plugin. Prefer
`npx create-dsh-plugin` for a fresh scaffold when the user has network access and wants
current dependency versions resolved automatically; reach for these templates when offline, when
adapting an existing plugin, or as a readable reference to explain a shape to the user.
