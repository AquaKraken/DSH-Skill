// Minimal, complete event/lifecycle plugin — zero required dependencies beyond
// ctx itself. See references/architecture.md §3 and references/design-principles.md
// before adding more than a couple of listeners.
import type { Context } from '@deepseek-ai/cordis'

export const name = 'dsh-my-observer'
// No `inject` needed here — session/event and tools/pre-execute are always
// available. Only add `inject` if you call a service (e.g. ctx.tools) directly.

export function apply(ctx: Context) {
  let sessionEvents = 0

  // Durable, always-emitted stream (emit — no return value, fire-and-forget).
  ctx.on('session/event', (session, event) => {
    sessionEvents += 1
    console.log(`[dsh-my-observer] session/event #${sessionEvents} type=${event.type}`)
  })

  // Intercepting the tool pipeline (waterfall) — ALWAYS call next() unless you
  // deliberately mean to veto every plugin downstream of you.
  ctx.on('tools/pre-execute', (exec, next) => {
    console.log(`[dsh-my-observer] about to run tool=${exec.name}`)
    return next()
  })

  // Any raw resource (timer/socket/watcher) MUST go through ctx.effect() so its
  // cleanup runs automatically when this plugin unloads.
  ctx.effect(() => {
    const timer = setInterval(() => {
      console.log(`[dsh-my-observer] heartbeat sessionEvents=${sessionEvents}`)
    }, 30_000)
    return () => clearInterval(timer)
  })

  console.log('[dsh-my-observer] listeners registered')
}
