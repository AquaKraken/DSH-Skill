# DSH / Cordis architecture (updated 2026-12-05)

DSH is a composition of Cordis plugins (`@deepseek-ai/dsh-base`, `@deepseek-ai/dsh-web-app`, etc.) grounded in Cordis's spatiotemporal composability model (`arXiv:2608.25512`). Your plugin is a peer of `llm`, `session`, `webserver`, and `agent-loop`, not a guest inside them.

**Confidence key:** `🟢` confirmed from official DSH source/docs (`deepseek-ai/deepseek-harness`) or real published plugin source — `🟡` consistent across secondary sources; verify against live install before shipping.

## 1. The four primitives

| Primitive | Role | Key invariant |
|---|---|---|
| **Context (`ctx`)** | Shared registry passed to `apply(ctx, config)` | All state/registrations flow through `ctx`; module-level globals break unload & isolation |
| **Service** | Named capability (`ctx.tools`, `ctx.llm`, `ctx.sessions`, `ctx.sessionController`, `ctx.settings`, `ctx.connection`, `ctx.skills`, ...) | Declare `export const inject = [...]`; Cordis holds the fiber `PENDING` until all injected services exist |
| **Event** | Typed pub/sub notification with declared dispatch mode | Decouples producers and consumers (`ctx.on(...)`) |
| **Effect** | Reversible registration: `ctx.effect(() => { acquire(); return cleanup }, 'label')` `🟢` | Disposers replay in reverse (LIFO) order on unload; pass a clear debug label |

**Load order is a dependency graph, never YAML list order.** Sibling rows start concurrently; only `inject` orders startup.

### Event dispatch modes

| Mode | Awaited | Order | Listener controls return value? |
|---|---|---|---|
| `emit` | No | Registration order | No (pure notification) |
| `waterfall` | No | Registration order (middleware) | Yes — **must call `next()`** unless deliberately vetoing downstream listeners |
| `parallel` | Yes | Concurrent | No |
| `serial` | Yes | Registration order | Yes |

## 2. Shape 1 — Tool plugin (`defineTool`) `🟢`

Confirmed from official `docs/user/develop/basic/tool.md` (`deepseek-ai/deepseek-harness`, checked 2026-12-05) and `@sugarforever/dsh-mcp-apps`:

```ts
import type { Context } from '@deepseek-ai/cordis'
import { defineTool } from '@deepseek-ai/dsh-tools'
import Schema from '@deepseek-ai/schemastery'

export const name = 'weather-lookup'
export const inject = ['tools']
export const Config = Schema.object({
  timeoutMs: Schema.number().min(1).default(15_000),
})

export function apply(ctx: Context, config: { timeoutMs: number }) {
  ctx.effect(
    () => ctx.tools.register(defineTool({
      name: 'get_weather',
      description: 'Look up current weather for a named city.',
      parameters: {
        city: { type: 'string', required: true, description: 'City name, e.g. "Tokyo".' },
      },
      output: {
        schema: {
          type: 'object',
          properties: {
            city: { type: 'string', required: true, description: 'City looked up.' },
            tempC: { type: 'number', required: true, description: 'Temperature in Celsius.' },
            summary: { type: 'string', required: true, description: 'One-line summary.' },
          },
          additionalProperties: false,
        },
        // Pure projection — re-run during session replay; keep output <= 8,192 chars.
        render: (_args, value) => [{ type: 'text', text: `${value.city}: ${value.tempC}C, ${value.summary}` }],
      },
      async execute(args, exec) {
        // Honor exec.signal (AbortSignal) and timeouts.
        return { city: args.city, tempC: 21, summary: 'Partly cloudy' }
      },
    })),
    'weather-lookup: get_weather',
  )
}
```

Key rules (`🟢`):
- Always wrap tool definitions in `defineTool(...)` so DSH infers/validates `args` and returns schema errors to the model for self-correction.
- Always wrap `ctx.tools.register(...)` in `ctx.effect(..., 'label')` for clean hot-reload and disposal.
- Set `additionalProperties: false` and mark required fields explicitly; keep `render()` pure (no side effects) and under 8,192 chars (compaction pruner threshold).
- Optional `presentationMeta: (args, value) => ({...})` attaches structured metadata for custom Web UI tool cards.
- Export `Config` as a Standard Schema validator (`@deepseek-ai/schemastery`), never a plain object (`docs/user/develop/basic/config.md` `🟢`).

## 3. Shape 2 — Event / lifecycle plugin

```ts
import type { Context } from '@deepseek-ai/cordis'

export const name = 'turn-complete-logger'

export function apply(ctx: Context) {
  let turns = 0

  ctx.on('session/event', (session, event) => {
    turns += 1
    console.log(`[turn-complete-logger] #${turns} type=${event.type} session=${session.id}`)
  })

  ctx.on('tools/pre-execute', (exec, next) => {
    console.log(`[turn-complete-logger] tool=${exec.name}`)
    return next() // Always delegate unless vetoing
  })

  ctx.effect(() => {
    const timer = setInterval(() => console.log(`[turn-complete-logger] turns=${turns}`), 30_000)
    return () => clearInterval(timer)
  }, 'turn-complete-logger: heartbeat')
}
```

Verify exact event names (`session/*`, `api-session/*`, `tools/pre-execute` `🟡`) against your installed DSH types or via Creator mode `cordis_inspect` before shipping.

## 4. Shape 3 — Web UI dual-half plugin & Shape 4 — MCP bridge

One npm package exports two separate runtimes (`🟢`):
- **Host half (`exports["."]`)**: runs in Node.js; owns tools, services, filesystem, subprocesses, and secrets.
- **Browser half (`exports["./client"]`)**: runs in the Web UI (`"dsh": { "client": { "platform": "web", "inject": [...] } }`); registers slot components and calls host via `ctx.connection.rpc`.

```jsonc
{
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

**MCP bridge security boundary (`🟢` `@sugarforever/dsh-mcp-apps`):** Connect stdio/Streamable-HTTP MCP servers on the host side, expose their tools as native DSH tools, and render `ui://` views inside a sandboxed iframe in the Web UI. **Never pass server URLs, commands, headers, env vars, or credentials to the browser** — expose only a `{ authority: 'loopback' }` RPC route scoped to your plugin.

## 5. Lifecycle & silent-failure triage

Fiber states: `PENDING -> LOADING -> ACTIVE -> UNLOADING -> DISPOSED` (with `FAILED` off to the side). `PENDING` means waiting on an injected service, not a crash.

If a plugin "does nothing", check in order:
1. Row appears in `npx @deepseek-ai/dsh --profile <name> --dump-config`.
2. Package resolves from `$DSH_HOME/profiles/<name>/node_modules`.
3. Every `inject`ed service is mounted (or check `cordis_inspect` in Creator mode).
