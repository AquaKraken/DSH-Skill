# Design principles and pitfalls

These are the rules that separate a plugin that's genuinely safe to hot-reload and uninstall
from one that merely appears to work in a single session. Most "why does my plugin behave
weirdly after a reload" bugs trace back to violating one of these.

## The core rules

1. **Every contribution is a reversible effect.** Register through `ctx.effect()` or `ctx.on()`,
   and never discard the disposer a `register()` call gives you. The runtime accumulates
   inverses and replays them in reverse (LIFO) order on unload — that composite teardown is
   *derived*, not something you write by hand, but only if every atomic piece was registered
   through `ctx` in the first place.

2. **Shared state lives behind a service key, never a module-level variable.** If two plugins
   need to read/write the same state, that state belongs on `ctx.<key>`, not a bare `let` at the
   top of a file. A module-level variable is invisible to the unload machinery — it leaks across
   reloads and breaks isolation between test/sandbox contexts.

3. **Depend via `inject`, never an optimistic lookup-with-null-check.** Put required services in
   `export const inject = [...]`. This is how the loader decides *when* to run your `apply()` —
   an ad-hoc "look it up, then check if it's null" pattern reintroduces exactly the class of
   crash the dependency system exists to prevent. Use `ctx.get('name')` (returns `undefined`)
   only for a genuinely *optional* service you're not injecting.

4. **The cleanup must actually undo the acquisition.** `ctx.effect(() => { const h = acquire();
   return () => release(h) })` — the runtime does not verify your inverse is correct, only that
   you supplied one. A `clearInterval` that doesn't stop the interval, or a "close" that leaves a
   socket half-open, will pass silently and leak.

5. **Keep order-dependent teardown inside one effect.** If B must clean up before A, register
   both inside a single `ctx.effect()` rather than two separate ones — inverses compose in
   reverse order automatically, but only within the scope you group them in.

6. **Prefer commutative, set-valued registries over ordered chains.** Tools and listeners are
   "sets you can add to and remove from independently" by design — that's what makes it safe for
   ten plugins to each register a tool without coordinating. Reach for an ordered
   chain/middleware pattern only when order genuinely matters, because ordered chains can't be
   removed independently without reasoning about position.

7. **When several implementations exist for one capability, put a broker in front of them.**
   Inject the broker as the single entry point; let it dispatch to whichever provider is active.
   This is what lets a provider swap without unloading every consumer.

8. **A capability is Service Definition + Providers + Consumers — consumers should only ever
   know the definition.** If a consumer imports a concrete provider module directly instead of
   going through the injected service key, you've re-coupled something the seam was designed to
   decouple.

9. **Acquiring is reversible; emitting is not.** Opening a connection or subscribing is something
   you can undo. Sending a message, writing bytes to an external system, or calling a paid API is
   not something the runtime can "undo" on unload — withhold the side effect until you're
   genuinely committed, or design a compensating action, rather than assuming reload safety
   extends past your plugin's boundary.

10. **State that must survive a reload belongs in a longer-lived service, not plugin-closure
    state.** A hot reload reverts the old fiber completely and reapplies from scratch — anything
    cached in a plugin-local variable is gone. If it needs to survive, it belongs on a service
    with a longer lifetime than your plugin.

11. **Never let two plugins depend on each other's service key.** Mutual `inject` means mutual
    `PENDING` forever — it's a predictable failure, but it won't self-heal. Break the cycle by
    factoring out a shared, dependency-free core that both depend on instead.

12. **Config composition is declarative, and patch rows *replace*, not merge.** A
    `cordis.patch.yml` row that targets an existing plugin id replaces that row's *entire*
    config — it is not a deep merge. If you're patching an existing plugin's settings, restate
    every field you want to keep, not just the one you're changing.

13. **Consume injected services via the `ctx.<key>` proxy; use `ctx.get()` only for optional
    ones.** The proxy enforces that you actually declared the dependency — calling `ctx.<key>`
    for something you didn't `inject` throws rather than silently returning `undefined`.

14. **Use isolation realms for anything multi-tenant, per-session, or sandboxed**, rather than
    forking provider code to give two consumers different values for what should be the same
    key.

15. **Give events a declared dispatch mode and a typed signature**, rather than hand-rolling a
    stringly-typed pub/sub. The dispatch mode (see `architecture.md`) is part of the contract —
    callers need to know whether they're in an `emit` (no return value matters) or a `waterfall`
    (forgetting `next()` is an implicit veto).

## Common mistakes that show up in real plugins

These map directly onto the rules above, phrased as the actual symptom you'll see:

- **Treating config-file order as load order** — sibling plugin entries start concurrently;
  only `inject` controls sequencing. If you need A ready before B, that's a dependency
  declaration, not a placement in a list.
- **A new service for every small extension** — most extensions are observers or policy
  listeners on an *existing* event, not a reason to invent a new service key.
- **A dropped disposer** — the most common source of "duplicate log lines after every hot
  reload" bugs. If you see registrations doubling, look for a timer/listener/connection that
  wasn't wrapped in `ctx.effect()`.
- **A partial-config-update handler that reconstructs the *whole* config object and writes it
  all back.** If your settings-update handler does `sanitize({...currentConfig, ...patch})` and
  then persists the entire sanitized object (not just the *changed* keys), a client sending one
  field can silently wipe every other persisted field it didn't mention. Only write back the
  keys that were actually present in the incoming patch.
- **A background job (like a TTS/synthesis queue) that deletes its own error state before the
  consumer can read it.** If a job fails, keep it queryable in an `error` state for a short,
  injectable TTL before removing it — otherwise a client polling for the result sees "job gone"
  instead of a useful error message, and the failure looks like it vanished.
- **Assuming a GitHub release tag means the package is on npm.** DSH ships fast; a repo can
  declare a new pre-release candidate before the registry's `latest`/`next` dist-tags catch up.
  Record the exact registry version you verified against, separately from the repo tag.
- **Calling a background process "started" the moment it's spawned**, without confirming it's
  actually listening/ready. A process that exits quietly while a consumer waits on a service
  that never arrives is a "phantom PENDING" that looks identical to a slow-starting dependency.

See `distribution.md` for the version-pinning trap specifically (it's common enough to deserve
its own section), and `case-study-lessons.md` for concrete, once-real bugs of exactly this shape.
