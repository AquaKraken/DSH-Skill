# Design principles and pitfalls

Rules that keep a DSH plugin safe to hot-reload, isolate, and cleanly uninstall.

## Core invariants

1. **Every contribution is a reversible effect.** Register through `ctx.effect()` or `ctx.on()` and never drop a disposer. Cordis replays inverses in reverse (LIFO) order on unload only if every piece was registered through `ctx`.
2. **Shared state lives behind a service key, never a module-level variable.** Module-level `let` state is invisible to Cordis disposal, leaks across HMR reloads, and breaks multi-context isolation.
3. **Depend via `inject`, not optimistic null checks.** Put required services in `export const inject = [...]`. Use `ctx.get('name')` (returns `undefined`) strictly for optional services.
4. **Cleanup must genuinely undo acquisition.** `ctx.effect(() => { const h = acquire(); return () => release(h) }, 'label')` — Cordis does not verify your inverse; half-closed sockets or surviving child processes leak silently.
5. **Group order-dependent teardown in one effect** when B must tear down before A.
6. **Prefer commutative, set-valued registries over ordered chains.** Independent tools/listeners compose cleanly; use ordered middleware (`waterfall`) only when sequence genuinely matters.
7. **Put a broker in front of swappable providers.** Consumers inject the broker so providers can swap without unloading every consumer.
8. **Separate Service Definition, Providers, and Consumers.** Consumers import only the definition/types, never concrete provider modules.
9. **Acquiring is reversible; external side effects are not.** Delay irreversible actions (sending messages, writing external state, paid API calls) until committed, or design compensating actions.
10. **State that must survive HMR belongs on a longer-lived service**, not inside plugin closure variables.
11. **Never create circular `inject` dependencies.** Mutual `inject` freezes both plugins in `PENDING` forever; extract a dependency-free shared core.
12. **Patch rows replace, never deep-merge.** A `cordis.patch.yml` row targeting an existing `id` replaces its entire `config` — restate every field you want to preserve.
13. **Access required services via `ctx.<key>` proxy; use `ctx.get()` for optional ones.** Calling `ctx.<key>` without declaring it in `inject` throws loudly rather than returning `undefined`.
14. **Use isolation realms** for multi-tenant, per-session, or sandboxed state instead of forking provider code.
15. **Declare typed events with explicit dispatch modes** (`emit`, `waterfall`, `parallel`, `serial`) instead of stringly-typed pub/sub.

## Real-world anti-patterns to avoid

- **Treating YAML order as load order:** sibling entries start concurrently; only `inject` orders startup.
- **Inventing a service for a simple observer:** most extensions belong on an existing event hook.
- **Dropped disposers:** causes duplicate tool registrations or doubled log lines after hot reload.
- **Whole-object config writeback:** sanitizing `{...defaults, ...patch}` and persisting the full object wipes unrelated saved settings. Persist only the keys present in the incoming patch.
- **Deleting failed async jobs immediately:** clients polling for status see "not found" instead of the real error. Keep `error` state queryable for a short `unref()`'d TTL.
- **Assuming a GitHub tag exists on npm:** check `npm view <pkg> dist-tags` separately from git tags.
- **Declaring a spawned subprocess "ready" at `spawn()`:** verify readiness (listening port/stdout sentinel) so a fast crash does not look like a slow `PENDING` dependency.
- **Oversized tool outputs (> 8,192 chars):** DSH's `compaction-tool-result-pruner` prunes the middle of tool results above `thresholdChars: 8192`. Keep `render()` summaries compact and spill large payloads to files when needed.
