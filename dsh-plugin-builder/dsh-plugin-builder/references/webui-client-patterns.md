# Web UI client (browser-half) patterns

This is the part of a DSH plugin most tutorials gloss over, because it isn't Cordis-specific —
it's "how does a browser bundle register itself into someone else's already-running app, and how
does it get data from the host without the host being able to push to it for free." The patterns
below are reconstructed from real, currently-published plugin source, not just docs — see the
🟢/🟡 confidence markers.

## 1. The browser half is a self-registering module, not a build artifact you import normally

The browser half (`lib/client.js`, referenced from `package.json`'s `"./client"` export) is
loaded by a host-provided module loader, not by a `<script src>` tag you control the timing of.
🟡 (consistent across sources, not read from the loader's own source this session):

```js
window.__ModuleLoader__.load({
  id: 'my-panel-plugin',        // MUST equal package.json's "name"
  factory: (require) => {
    const react = require('react')   // 'react' is a shell-provided module, not your own copy
    return {
      inject: ['slots'],             // the client-side services THIS closure needs
      apply(ctx) {
        // register your component into a slot here — see §2
      },
    }
  },
})
```

The 🟢-confirmed real client entry point (a `.tsx` file, compiled by a bundler — `tsdown` in the
real example — into that closure-factory shape) looks like a normal Cordis plugin, just typed
against `ClientContext` instead of `Context`:

```tsx
import type { ClientContext } from '@deepseek-ai/dsh-client-runtime/client'
import type { ConnectionHandle } from '@deepseek-ai/dsh-client-connection/client'
import type {} from '@deepseek-ai/dsh-client-ui-tool/client'   // side-effect import: augments the slots type map

export const inject = ['connection', 'slots']

export async function apply(ctx: ClientContext): Promise<void> {
  // ... see §3 for the RPC call, §2 for the slot registration ...
}
```

Two things that will bite you if you skip them:

- **The loader `id` (if you're hand-writing the closure form) must exactly equal your package's
  `name`.** A mismatch means the host can load your bundle but can't correctly attribute/dispose it.
- **Do not do DOM work at module top level.** `apply()` runs when the loader materializes your
  plugin, not at import time. An `apply` that throws can fail the *entire* web shell's boot, not
  just your panel — wrap real DOM/network wiring so a failure stays scoped to your plugin.

## 2. Slots — the entire "panel API" is slot registration

There is no separate "create a panel" API distinct from registering a component into a named
slot with `ctx.slots.register(...)`. 🟢-confirmed shape, from real source:

```tsx
ctx.effect(
  () => ctx.slots.inject('tool.call.toolview', () => ctx.slots.register(
    { name: 'tool.call.toolview', key: tool.publicName },   // NOTE: `key`, not `id`
    props => <MyComponent {...props} tool={tool} />,
  )),
  `my-plugin: ${tool.publicName} view`,
)
```

`ctx.slots.inject(slotName, factory)` wraps the registration — it appears to gate registration on
the named slot type actually existing in this DSH build (analogous to a service-level `inject`,
but for a specific slot rather than a whole service), so a UI-slot rename/removal degrades your
plugin instead of throwing at load time. Wrap the whole thing in `ctx.effect(..., 'label')` per
the pattern in `architecture.md`.

Known real/plausible `list`-slot names (🟡 unless marked 🟢) — many plugins can each add an entry,
and you supply a stable `key`/`id` matching your package or item name:

- `tool.call.toolview` 🟢 — how a tool's result gets a custom rendering (used by the MCP-bridge
  case study to open a sandboxed iframe App instead of plain text).
- `shell.overlay` 🟡 — a floating layer anywhere on screen.
- `sidebar.footer.action` 🟡 — an icon/button in the sidebar's action row.
- `conversation.input.left` 🟡 — a control docked to the left of the message composer.
- `conversation.chat.assistant-actions` 🟡 — an action shown alongside each assistant message.
- `conversation.session.header.utilities` 🟡 — a small always-mounted control in a session's
  header; a natural home for a background watcher with no visible chrome most of the time.
- `settings.section` 🟡 — a card in the Settings page.

`single`-slots (`root` / `sidebar` / `conversation` / `details`, per 🟡 sources) are whole-surface
replacements — registering twice throws. These are for *replacing* a whole surface, not adding
alongside the default one.

## 3. Host ↔ browser data — the RPC bridge is the first-class mechanism, not a workaround

**There is a built-in, loopback-scoped host↔browser RPC channel** (`ctx.connection` on both
sides, from `@deepseek-ai/dsh-client-connection` on the client and the equivalent host-side
service, injected as `'connection'`). This is 🟢-confirmed, and is the mechanism to reach for
*first* for anything that's fundamentally request/response — don't default straight to hand-rolled
HTTP polling for something the RPC bridge already does more simply and more securely.

Host side — register a handler:

```ts
export const inject = ['tools', 'connection']

export async function apply(ctx: Context, config: PluginConfig) {
  ctx.effect(
    () => ctx.connection.rpc.handle(
      '/my-plugin',                                  // a route scoped to this plugin
      async (endpoint, payload, signal) => {
        switch (endpoint) {
          case 'do-thing': return { ok: true, value: await doThing(payload) }
          default: return { ok: false, error: { code: 'bad-request', message: `Unknown endpoint ${endpoint}` } }
        }
      },
      { authority: 'loopback' },                       // security boundary — see architecture.md §4
    ),
    'my-plugin: RPC handler',
  )
}
```

Browser side — call it:

```ts
const connection = (ctx as unknown as { connection: ConnectionHandle }).connection
const result = await connection.rpc.call('/my-plugin', 'do-thing', { some: 'payload' })
if (!result.ok) throw new Error(result.error.message)
// result.value is your handler's returned value
```

Reach for this before inventing a plugin-owned HTTP route + polling loop. Keep the
**chunk-handoff / polling pattern** below only for genuinely time-sliced, continuous streaming
(e.g. one audio chunk at a time from a local TTS engine) where a single request/response doesn't
fit the shape — an RPC `call` that blocks until an entire multi-second audio buffer is ready is a
worse UX than progressively pulling chunks.

### The chunk-handoff / polling pattern (for continuous streaming specifically)

Used for streaming audio in a real, complex voice plugin (🟡 — this plugin's own session
evidence, not independently re-confirmed against current source this session):

1. Host does the slow work (e.g. synthesize one chunk of audio) and publishes "current chunk" in
   an in-memory handoff object, keyed by job id.
2. Browser polls (or, better, calls the RPC bridge repeatedly) for the next chunk.
3. Browser consumes the chunk (e.g. plays it via the Web Audio API) and acknowledges.
4. Host, seeing the ack, resolves the wait and moves on to producing the next chunk.

This keeps exactly one chunk "in flight" at a time — simple to reason about — at the cost of not
pipelining ahead. Failure modes to design around explicitly (both are real, previously-fixed
bugs — see `case-study-lessons.md`):

- **An empty/terminal response is ambiguous between "still working" and "job doesn't exist
  anymore"** unless you make that distinction explicit — give the handoff object an explicit
  `hasJob(id)` liveness check the route consults before returning a terminal signal.
- **A published-but-unacknowledged chunk needs a watchdog** that auto-releases it if the browser
  disappears without acking (a closed tab, a dropped connection) — otherwise the host waits on an
  ack that will never come.

### The job/queue pattern (for anything with real state transitions)

- Model states explicitly: `queued → generating → playing/paused → done`, with a distinct
  `error` terminal state.
- On failure, **do not delete the job immediately.** Keep it queryable in the `error` state for a
  short TTL (an `unref()`'d timer, so it doesn't keep the process alive) with a useful message —
  this was a real, previously-shipped bug: a job that failed and was deleted before the next poll
  saw it looked to the browser exactly like "job gone," not "job failed."

## 4. Config schema — `@deepseek-ai/schemastery`

🟢-confirmed real dependency and pattern (from `dsh-mcp-apps`'s `config.ts`). A plugin's own
static config (as opposed to user-editable settings-UI state) is declared with
`@deepseek-ai/schemastery`'s `Schema` builder and exported as `Config`:

```ts
import Schema from '@deepseek-ai/schemastery'

export const ConfigSchema = Schema.object({
  serverName: Schema.string().required(),
  timeoutMs: Schema.number().min(1).default(60_000),
  enabled: Schema.boolean().default(true),
})
export const Config = ConfigSchema
```

`Schema.union([...])` plus `Schema.transform(union, value => value, true)` (the trailing `true`
requests strict-mode validation of the *selected* branch) is the real pattern used for a
config shape that varies by a discriminant field (e.g. `transport: 'stdio' | 'streamable-http'`)
— it prevents stale fields from an old branch leaking into the resolved config.

If your plugin *also* exposes a Settings-page card the user edits live (as opposed to static
config resolved at load time), remember the config-persistence rule from
`design-principles.md` #12: a naive "merge the incoming partial patch over defaults, then persist
the whole sanitized object" handler will silently wipe any field the caller's patch didn't
mention. Only persist the keys that were actually present in the incoming patch.

## 5. The CSS design-token system — style with variables, not hardcoded colors

🟡 (observed in a real installed reference plugin's compiled client bundle, not independently
re-confirmed against current source this session). Real plugin UIs style entirely through the
host's CSS custom-property (design-token) system so they automatically match the user's active
theme/skin, including day/night mode. Observed token families:

- `--dsw-alias-border-l1`, `--dsw-alias-border-l2` — border colors at different emphasis levels.
- `--dsw-alias-bg-layer-1` — a card/surface background.
- `--dsw-alias-label-primary`, `--dsw-alias-label-secondary` — text color at different emphasis.
- `--dsw-alias-state-error-primary`, `--dsw-alias-state-success-primary` — semantic status colors.
- `--dsw-static-deepseek-*`, `--dsw-static-neutral-bluish-*` — the underlying static palette a
  theme/skin remaps.
- `--dsw-specific-bubble-*`, `--dsw-specific-sidebar-*` — component-specific overrides.

A plugin that hardcodes hex colors instead of these variables will look wrong (or break
entirely) under a different skin — treat the token system as a real compatibility surface.

## 6. Building the client bundle

The real example builds both halves with `tsdown` (`"build": "tsdown && tsc -p tsconfig.types.json"`)
— a modern bundler wrapping esbuild/rolldown — driven by the package's own `tsdown`/build config,
outputting `lib/index.js` (host) and `lib/client.js` (browser) plus a `lib/types/` tree for
`.d.ts` files. Keep the host side free of any browser-only import, and the client side free of
any Node-only import (`fs`, `child_process`, etc.) — the two halves are bundled and run in
completely separate runtimes even though they live in one package and one `src/` tree.
