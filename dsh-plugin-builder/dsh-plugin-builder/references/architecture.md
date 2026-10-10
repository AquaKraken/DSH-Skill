# DSH / Cordis architecture

DSH is built on Cordis, a general-purpose plugin runtime. DSH itself is just a specific
composition of Cordis plugins (`@deepseek-ai/dsh-base`, `@deepseek-ai/dsh-web-app`, etc.) —
your plugin is a peer of `llm`, `session`, `webserver`, and `agent-loop`, not a guest inside them.

**Confidence key used throughout this file:** 🟢 confirmed directly in real, currently-published
plugin source (`@sugarforever/dsh-mcp-apps` and the reference tutorial's own worked examples) —
🟡 stated consistently across sources but not read from a live install this session — always
re-verify per `verification-and-engineering-discipline.md` before relying on it.

## 1. The four primitives

| Primitive | What it's for | Key property |
|---|---|---|
| **Context (`ctx`)** | The object your plugin receives; the shared registry every plugin reads/writes through | Everything flows through it — a module-level variable two plugins share is invisible to the runtime and breaks isolation |
| **Service** | A named capability on a stable key (`ctx.tools`, `ctx.llm`, `ctx.sessions`, `ctx.settings`, `ctx.webServer`, `ctx.connection`, ...) | Consumers `inject` the key; the runtime only runs `apply()` once every injected service exists, and unloads a consumer if its dependency later disappears |
| **Event** | A typed notification producers emit and consumers listen for, with a declared dispatch mode | Decouples producer from consumer — the tool registry doesn't need to know your plugin exists to notify it |
| **Effect** | A reversible registration — `ctx.effect(() => { acquire(); return cleanup }, 'debug label')` 🟢, or the disposer returned by `ctx.on()` / `ctx.tools.register()` | The runtime accumulates disposers and replays them in reverse order on unload — this is *why* unloading a DSH plugin is safe. The optional second string argument is a debug label that shows up in logs/dumps — real plugins use it (e.g. `` `mcp-apps(${config.serverName}): connection` ``) so use it for anything non-obvious |

**Load order is a dependency graph, not a file/YAML list.** A plugin that needs `ctx.tools`
declares `export const inject = ['tools']`; the loader holds it `PENDING` until that service
exists, and will unload/reload it automatically if the service disappears and comes back. Don't
reason about "what mounts first" — reason about "what does this depend on."

### Event dispatch modes

| Mode | Awaited? | Order | Has a return value the listener controls? |
|---|---|---|---|
| `emit` | no | registration order | no — pure notification |
| `waterfall` | no | registration order, around-middleware style | yes — each listener wraps the next |
| `parallel` | yes | all at once | no |
| `serial` | yes | registration order | yes |

`waterfall` is the one that bites people: a listener that forgets to call its `next()`
continuation doesn't just skip its own logic — it silently swallows the default behavior for
every plugin downstream of it. If you're intercepting a tool call to log it, always delegate to
`next()` unless you deliberately mean to veto.

## 2. Shape 1 — Tool plugin (the model-callable capability)

A tool plugin registers a schema-validated, model-callable action. The runtime validates
`parameters` before your code runs, and turns your typed return value into whatever
representation the model or UI needs. This is 🟢 confirmed near-verbatim against a real,
currently-published, tested plugin (`@sugarforever/dsh-mcp-apps`, MIT, v0.1.2):

```ts
import type { Context } from '@deepseek-ai/cordis'
import type {} from '@deepseek-ai/dsh-tools'
import { ConfigSchema, type Config as PluginConfig } from './config.ts'

export const name = 'weather-lookup'
export const inject = ['tools']          // don't run apply() until the tool registry exists
export const Config = ConfigSchema        // the plugin's OWN static config, resolved before apply() runs

export async function apply(ctx: Context, config: PluginConfig) {
  ctx.effect(
    () => ctx.tools.register({
      name: 'get_weather',
      description: 'Look up the current weather for a named city.',
      parameters: {
        city: { type: 'string', required: true, description: 'City name, e.g. "Tokyo".' },
      },
      output: {
        schema: {
          type: 'object',
          properties: {
            city: { type: 'string', required: true, description: 'City looked up.' },
            tempC: { type: 'number', required: true, description: 'Temperature in Celsius.' },
            summary: { type: 'string', required: true, description: 'One-line conditions summary.' },
          },
          additionalProperties: false,
        },
        // Pure projection of the returned value into model/UI content — no side
        // effects, because it can be re-run during session replay, not just live.
        render: (_args, value) => [{ type: 'text', text: `${value.city}: ${value.tempC}°C, ${value.summary}` }],
      },
      async execute(args, exec) {
        // exec carries an AbortSignal (exec.signal) and a per-call timeout — honor both.
        return { city: args.city, tempC: 21, summary: 'Partly cloudy' }
      },
    }),
    'weather-lookup: get_weather',   // debug label — shows up in logs/--dump-config
  )
}
```

Design details that matter (all 🟢 observed in real plugin source):

- Wrap the `register()` call in `ctx.effect(() => ..., 'label')` explicitly — don't assume the
  registration auto-attaches its own disposer to the plugin lifecycle.
- Always declare `additionalProperties: false` on object schemas and mark every field you rely
  on as `required: true`, or downstream rendering code has to guard against `undefined`.
- `render()` must be a pure projection — no side effects.
- A tool can also declare `presentationMeta: (args, value) => ({...})` to attach structured
  metadata a Web UI can use to render a richer card (this is exactly how the MCP-Apps case study
  in §4 tells the Web client which tool calls should open an interactive App view instead of
  plain text).
- The plugin's own static configuration (server URL, timeouts, feature flags — not
  user-facing settings UI state) is declared as an exported `Config` schema and DSH resolves and
  injects it as `apply()`'s second argument, validated before your code runs.

## 3. Shape 2 — Event / lifecycle plugin (observe, intercept, or run alongside)

Zero dependency on anything except `ctx` itself if you're only listening to durable, always-on
event streams:

```ts
import type { Context } from '@deepseek-ai/cordis'

export const name = 'turn-complete-logger'

export function apply(ctx: Context) {
  let turns = 0

  // A durable, always-emitted stream — fires whenever a session's log grows.
  ctx.on('session/event', (session, event) => {
    turns += 1
    console.log(`[turn-complete-logger] #${turns} type=${event.type} session=${session.id}`)
  })

  // Intercepting a pipeline stage (waterfall) — you MUST call next() unless you
  // deliberately mean to veto the default behavior for every plugin after you.
  ctx.on('tools/pre-execute', (exec, next) => {
    console.log(`[turn-complete-logger] about to run tool=${exec.name}`)
    return next()
  })

  // A raw resource (timer/socket/watcher) that Cordis doesn't manage for you —
  // wrap it in ctx.effect() so its cleanup runs on unload.
  ctx.effect(() => {
    const timer = setInterval(() => console.log(`[turn-complete-logger] heartbeat turns=${turns}`), 30_000)
    return () => clearInterval(timer)
  }, 'turn-complete-logger: heartbeat')
}
```

The exact event names (`session/event`, `tools/pre-execute`) are 🟡 — plausible and consistent
with the tutorial's description of the pattern, but not read verbatim from source this session.
Confirm the exact event name/payload shape against the installed version before shipping.

## 4. Shape 3 — Web UI panel (dual-half plugin), and Shape 4 — MCP bridge

A real browser-visible extension — a settings card, a floating overlay, a composer button, or a
bridge into an external tool ecosystem (MCP) — is one npm package with **two halves**:

- **Host half** (`exports["."]`) — runs in the Node process. Registers tools/services, owns
  filesystem/process/network/credential access.
- **Browser half** (`exports["./client"]`) — runs inside the Web UI's own bundle, on the
  `"platform": "web"` the package declares. It is itself a small Cordis-shaped plugin, but *for
  the browser*: it registers a UI component into a named **slot**, or opens a host↔browser RPC
  channel. See `webui-client-patterns.md` for the full detail on both.

`package.json` declares both halves — this is 🟢, taken directly from the real, published
`@sugarforever/dsh-mcp-apps` (v0.1.2) manifest:

```jsonc
{
  "name": "@sugarforever/dsh-mcp-apps",
  "type": "module",
  "main": "lib/index.js",
  "exports": {
    ".": { "types": "./lib/types/index.d.ts", "default": "./lib/index.js" },
    "./client": { "types": "./lib/types/client/index.d.ts", "default": "./lib/client.js" },
    "./package.json": "./package.json"
  },
  "dsh": {
    "bundle": { "patch": "./cordis.patch.yml" },
    "client": {
      "platform": "web",
      "inject": ["@deepseek-ai/dsh-client-connection", "@deepseek-ai/dsh-client-ui-tool"]
    }
  }
}
```

### Shape 4 — MCP bridge (a fully worked, real example)

`@sugarforever/dsh-mcp-apps` is a production-quality, tested, CI-published example of exactly
this shape: it connects DSH to one Model Context Protocol server (stdio or Streamable HTTP),
registers that server's tools as native DSH tools on the host side, and — for any tool whose
result carries a `ui://` resource — renders that tool's result as a **sandboxed iframe** in the
Web UI via an "AppBridge," rather than a plain React component. The full architecture, in its
own words: the model calls a native Harness tool, which drives a host-side MCP client talking to
the MCP server; a loopback-only RPC channel (see below) connects that host MCP client to the
Web UI's tool card, which renders a sandboxed iframe View that itself talks to the MCP server's
`ui://` resources.

Security boundary worth copying directly: **the browser never receives the server URL, command,
headers, environment variables, or credentials** — those stay host-side, and the browser only
ever reaches the host through a `loopback`-authority RPC route scoped to this one plugin. This is
the reference pattern for shape E from a security standpoint: don't let "there's a UI for it"
become a reason to hand the browser anything privileged.

## 5. Lifecycle states

A plugin fiber moves through: `PENDING` → `LOADING` → `ACTIVE` → `UNLOADING` → `DISPOSED`, with
a `FAILED` branch off to the side. `PENDING` means "waiting on an injected dependency" — it is
normal, not an error, and the fiber will activate automatically the moment the dependency
appears. Don't treat a plugin stuck at `PENDING` as broken until you've confirmed the service it
depends on is actually mounted (`--dump-config` again).

## 6. Where to look when something "does nothing"

An unresolved plugin module path can fail silently into the Cordis logger rather than crash the
process, and if you haven't wired up a console/log exporter yet, that failure report can be
missed entirely. If a plugin appears to have zero effect: (1) confirm the row exists in
`--dump-config`, (2) confirm the package/module path actually resolves from the profile's
`node_modules`, (3) confirm every `inject`ed service is actually present, in that order.
