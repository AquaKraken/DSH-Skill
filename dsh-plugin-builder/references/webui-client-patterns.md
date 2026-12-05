# Web UI client (browser-half) patterns (updated 2026-12-05)

Browser-half bundles run inside the DSH Web UI shell (`"dsh": { "client": { "platform": "web" } }`), separate from the Node.js host process.

## 1. Client entry point (`🟢`)

Compile `src/client/index.tsx` to `lib/client.js` (e.g. with `tsdown`). Write it as a Cordis-shaped plugin typed against `ClientContext`:

```tsx
import type { ClientContext } from '@deepseek-ai/dsh-client-runtime/client'
import type { ConnectionHandle } from '@deepseek-ai/dsh-client-connection/client'
import type {} from '@deepseek-ai/dsh-client-ui-tool/client' // augments slots type map

export const inject = ['connection', 'slots']

export async function apply(ctx: ClientContext): Promise<void> {
  // Register slots (§2) and call host RPC (§3) here.
}
```

Critical rules:
- If hand-writing a `window.__ModuleLoader__.load({ id, factory })` wrapper (`🟡`), `id` must exactly match `package.json`'s `name`, and `react` must come from the shell's `require('react')`.
- **No DOM or network work at module top level.** Wrap risky wiring inside `apply()` so an exception stays isolated and cannot crash the entire Web UI boot.
- Keep Node-only imports (`fs`, `child_process`, `path`) strictly out of `src/client/`.

## 2. Slots — the entire panel API (`🟢`)

Register UI components into named slots using `ctx.slots.inject(...)` + `ctx.slots.register(...)` wrapped in `ctx.effect(...)`:

```tsx
ctx.effect(
  () => ctx.slots.inject('tool.call.toolview', () => ctx.slots.register(
    { name: 'tool.call.toolview', key: tool.publicName }, // `key`, not `id`
    props => <MyComponent {...props} tool={tool} />,
  )),
  `my-plugin: ${tool.publicName} view`,
)
```

`ctx.slots.inject(slotName, factory)` gates registration on the slot existing in the active DSH build, preventing crashes if a slot is renamed. In Creator mode, query `runtimeSlots.listSubTree` / `cordis_inspect` (`🟢` verified from official DSH showcase) to confirm exact live slot names.

Observed `list`-slots (`🟢` confirmed, `🟡` verify on target build):
- `tool.call.toolview` `🟢` — custom tool-call result renderer (e.g., MCP `ui://` iframe).
- `shell.overlay` `🟢` — frame-wide floating layer (e.g., always-on-top widget/timer).
- `sidebar.footer.action` `🟡` — icon/button in sidebar footer.
- `conversation.input.left` `🟡` — control docked left of composer.
- `conversation.chat.assistant-actions` `🟡` — action button on assistant messages.
- `conversation.session.header.utilities` `🟡` — always-mounted session header utility / zero-render watcher.
- `settings.section` `🟡` — card in Settings page.

`single`-slots (`root`, `sidebar`, `conversation`, `details` `🟡`) replace an entire surface; registering twice throws.

## 3. Host ↔ browser data: RPC bridge first (`🟢`)

Use DSH's built-in loopback RPC channel (`ctx.connection.rpc`) for request/response before inventing custom HTTP endpoints or polling loops.

Host half:
```ts
export const inject = ['tools', 'connection']

export async function apply(ctx: Context, config: PluginConfig) {
  ctx.effect(
    () => ctx.connection.rpc.handle(
      '/my-plugin',
      async (endpoint, payload, signal) => {
        switch (endpoint) {
          case 'do-thing': return { ok: true, value: await doThing(payload, signal) }
          default: return { ok: false, error: { code: 'bad-request', message: `Unknown endpoint ${endpoint}` } }
        }
      },
      { authority: 'loopback' },
    ),
    'my-plugin: RPC handler',
  )
}
```

Browser half:
```ts
const connection = (ctx as unknown as { connection: ConnectionHandle }).connection
const result = await connection.rpc.call('/my-plugin', 'do-thing', { some: 'payload' })
if (!result.ok) throw new Error(result.error.message)
```

### Continuous streaming (chunk-handoff) & async job queues (`🟡`)

Reserve chunk-handoff / polling for genuinely time-sliced streams (e.g. local TTS audio):
1. Host synthesizes one chunk and stores it in a keyed handoff slot; browser pulls, plays, and acks; host releases the next chunk.
2. **Disambiguate "working" vs "gone":** expose `hasJob(id)` so an empty response never masquerades as a missing job.
3. **Ack watchdog:** auto-release unacknowledged chunks if the tab closes or network drops.
4. **Preserve error state with a TTL:** model `queued -> generating -> playing/paused -> done | error`. Never delete a failed job immediately — retain it in `error` state with an `unref()`'d TTL timer so the next poll surfaces the actual failure.

## 4. Config schema (`@deepseek-ai/schemastery`) (`🟢`)

Cordis requires `Config` to implement Standard Schema — never export a plain object (`docs/user/develop/basic/config.md` `🟢`). Use `@deepseek-ai/schemastery`:

```ts
import Schema from '@deepseek-ai/schemastery'

export const ConfigSchema = Schema.object({
  serverName: Schema.string().required(),
  timeoutMs: Schema.number().min(1).default(60_000),
  enabled: Schema.boolean().default(true),
})
export const Config = ConfigSchema
```

For discriminated unions (e.g. `transport: 'stdio' | 'streamable-http'`), wrap with `Schema.transform(Schema.union([...]), v => v, true)` so stale fields from another branch cannot leak. For live Settings-card patches, persist **only the keys present in the incoming patch** — never overwrite unrelated fields with defaults.

## 5. CSS design tokens (`🟡`)

Style with host CSS custom properties so components adapt to active skins and dark/light themes instead of hardcoding hex colors:
- Borders: `--dsw-alias-border-l1`, `--dsw-alias-border-l2`
- Surfaces & text: `--dsw-alias-bg-layer-1`, `--dsw-alias-label-primary`, `--dsw-alias-label-secondary`
- Semantic states: `--dsw-alias-state-error-primary`, `--dsw-alias-state-success-primary`
- Component/static families: `--dsw-static-deepseek-*`, `--dsw-static-neutral-bluish-*`, `--dsw-specific-bubble-*`, `--dsw-specific-sidebar-*`

## 6. Building both halves (`🟢`)

Use `tsdown` + `tsc -p tsconfig.types.json` to emit `lib/index.js`, `lib/client.js`, and `lib/types/**/*.d.ts` cleanly.
