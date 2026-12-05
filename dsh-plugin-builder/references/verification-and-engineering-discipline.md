# Verification-first engineering discipline

Every concrete DSH fact is dated evidence, not a permanent contract. This discipline keeps plugins reliable across breaking developer-preview releases.

## 1. Source authority order

When sources disagree, trust the higher tier (unless a newer source at the same or higher tier supersedes it):
1. The exact installed/targeted DSH version inspected live (including Creator mode `cordis_inspect`).
2. Current official DSH source code and generated `.d.ts` types (`deepseek-ai/deepseek-harness`).
3. Current official DSH docs (`deepseek-harness.github.io/deepseek-harness/`).
4. Official in-repo examples/cookbooks in the same version family.
5. Maintained, tested, CI-published third-party plugins using the same seam.
6. Community tutorials and directories.
7. Videos, blog posts, slides, screenshots, or old session notes.

A single source can straddle tiers (e.g., an intro slide showing `ctx.tools.add` while the real repo shown later uses `ctx.tools.register` — tier 5 beats tier 7). Never copy old dependency pins blindly; query `npm view <pkg> dist-tags`.

## 2. First state probe (before writing code)

Record before editing:
- DSH version, Node.js version, `pnpm` version, OS/platform.
- Target profile (`web`, `headless`, or custom) and install method.
- Plugin shape (tool / event / dual-half UI / MCP bridge).
- Working-tree status **and** installed profile copy (`$DSH_HOME/profiles/<name>/node_modules/<pkg>/` — hoisted copies drift from source).
- Live process/port state (never assume a PID or port from earlier in the session).

## 3. No-fabrication gate for uncertain APIs

Before writing code against an uncertain DSH API:
1. Search official docs for the symbol.
2. Locate the owning `@deepseek-ai/*` package and read its `.d.ts` / implementation.
3. Find one in-repo precedent (and one external plugin precedent if third-party-facing).
4. Record: package/version, file path, symbol, `inject` requirement, I/O shape, disposer behavior, host/client boundary.
5. **If you cannot point to a current source/type proving the API exists, do not implement it as if it does.** Find its replacement or mark it unresolved.

## 4. Build the smallest vertical slice first

Prove one end-to-end path before adding polish, caching, or extra UI:
- **Tool:** declared (`defineTool`) -> visible in `--dump-config` -> model calls it -> renders -> cleans up on unload.
- **UI plugin:** host + client build -> slot/RPC registered -> user action -> host round-trip -> UI reflects result.
- **MCP bridge:** config validated -> connected -> tools discovered -> executed -> torn down on disposal.
- **Binary wrapper:** binary discovered -> one command -> output parsed -> error surfaced -> child killed on disposal.

## 5. Four testing layers

1. **Static/type/build:** `tsc --noEmit`, `tsdown`, `exports`, `lib/types/**/*.d.ts`, `cordis.patch.yml`.
2. **Focused unit/regression tests:** schema acceptance/rejection, partial config update preserves unrelated fields, failed job stays observable until TTL, disposer prevents duplicates across double-reload, spawned child process actually terminates on unload.
3. **Disposable profile integration:** `dsh plugin --profile <tmp> add` + `--dump-config` + boot check without risking the primary profile.
4. **Live end-to-end:** real carrier verification. Explicitly mark browser-gesture items (mic, audio playback, tab close, visual layout) as human/browser-verified — never infer them from HTTP 200.

## 6. Error-path, config, and process discipline

- **State machine first:** `idle -> starting -> active -> success | failure -> observable error -> cleanup`. Never delete failed jobs before polling clients can read the error; use injectable `unref()`'d TTL timers.
- **Config preservation:** always test "set A -> patch B only -> read back A unchanged", plus defaults, invalid values, restart persistence, and missing-item fallback.
- **Subprocess/binary hygiene:** idempotent single-start, observable startup failure, verified child termination on disposal, deep asset-tree integrity checks (not just top-level `.exe` existence), and no silent runtime substitutions.

## 7. Security review before release

Answer concretely: what can the plugin read/write, what processes can it spawn/kill, what network hosts can it reach, what credentials can it access, can model tool calls reach privileged actions, is input validated before shell/FS/network calls, can the browser reach privileged host actions without authorization (`{ authority: 'loopback' }`), and is unload cleanup guaranteed? Keep model-callable tools narrow.

## 8. Interruption resilience & Definition of Done

If interrupted mid-task, resume via `persist -> probe -> inspect -> reconcile -> continue` — never blindly re-run mutating commands. After two identical failures, stop and read the actual error.

**Definition of Done:**
- Contract verified from source (not memory).
- Vertical slice, config validation, disposers, and observable errors implemented.
- All 4 testing layers passed (browser-only items honestly tagged).
- Clean disposable-profile install, coherent manifest/exports/patch, documented compatibility range, and verified uninstall/rollback.
- Durable closing report written to disk (plugin/DSH versions, API evidence, PASS/PARTIAL/BLOCKED per layer, risks, rollback, next actions). Never upgrade `PARTIAL`/`UNKNOWN` to `PASS` by inference.
