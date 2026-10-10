# Verification-first engineering discipline

DSH is an active developer preview. Every fact in this skill — including the corrected, 🟢
re-verified facts in `architecture.md`, `webui-client-patterns.md`, and `distribution.md` — is
evidence gathered on a specific date, not a permanent contract. This file is the discipline that
keeps a plugin correct as the ground shifts, independent of which specific facts turn out to
have moved by the time you're reading this.

## 1. Authority order

When sources disagree, trust them in this order, unless a newer official source explicitly
supersedes it:

1. The exact DSH version currently installed/targeted, inspected directly.
2. Current official DSH source code and current type definitions.
3. Current official DSH developer documentation.
4. Current official examples in the same repository/version family.
5. A maintained, currently-published, working third-party plugin using the same extension seam
   (this is the tier `architecture.md`'s 🟢 facts come from).
6. Community tutorial repositories (this is the tier most of this skill's 🟡 facts come from).
7. Videos, blog posts, screenshots, or old session notes.

A lower-tier source can reveal a pattern worth investigating, but it cannot override current
source evidence. **A slide deck's simplified pseudocode is tier 7, even when the same talk later
shows tier-5 real repository code** — this happened in the research for this skill itself: an
intro slide showed `ctx.tools.add(...)`, while the same video's own case-study segment, on a real
GitHub repo, showed `ctx.tools.register(...)` — the one that also matches every other tier-4/5
source. When a single source contradicts itself across tiers, the higher tier wins even if it
appeared first or looks more "official" in the slide's own framing.

If an example contains an API that cannot be found in the current source tree or current type
definitions, stop using that API and find its current replacement. Do not copy an old
dependency version just because a tutorial or an existing plugin uses it — see
`distribution.md` §3 for a live, dated illustration of exactly this trap.

## 2. First state probe, before any code

Before changing or writing anything, establish the target environment and record it:

- DSH version, Node version, package-manager version, OS/platform.
- Target profile (`web`, `headless`, or another carrier).
- Plugin package name and intended install method.
- Which seam this plugin is (tool / event / dual-half UI / MCP bridge — see `architecture.md`).
- Source repository/commit or package version, if adapting an existing plugin.
- Current working-tree status and current installed profile/package state.

For an existing plugin, inspect the actual source **and the actual installed copy** before
editing — they can differ (see `distribution.md` §5 on hoisted-linker source/installed drift).
For a live DSH instance, probe the real process/port/profile state — never trust a PID, port, or
running-bundle assumption from earlier in a session without checking it again.

## 3. No-fabrication gate for API discovery

Whenever a required API is uncertain, do a targeted probe rather than writing plausible-looking
code:

1. Search current official docs for the feature name.
2. Find the subsystem/package that owns it.
3. Read the current type/interface/implementation around the exact symbol.
4. Find one current in-repo precedent, and one current external-plugin precedent if the feature
   is third-party-facing.
5. Record the exact evidence: package/version, file path, exported symbol, injection
   requirement, input/output shape, cleanup/disposer behavior, client/server boundary, and the
   test/example that proves it.
6. Only then write the code.

**If you cannot point to a current source/type/example proving a DSH API exists, do not
implement it as if it does.** Find the replacement, state the missing contract explicitly, or
mark the item unresolved. Never bend an API to fit a design you'd already committed to before
checking — this is precisely the mistake that produces a plugin which "looks plausible" and
fails the moment it's actually loaded.

## 4. Build the smallest vertical slice first

Before implementing every feature, make one complete path work end to end:

- **Tool:** declared → loader sees it in `--dump-config` → model can call it → executes →
  result renders → cleanup runs on unload.
- **UI plugin:** host entry → client entry → slot (or RPC route) registered → visible/reachable
  → user action → host round-trip → result reflected in UI state.
- **MCP bridge:** config validated → connection established → tool/resource discovery →
  execution → cleanup on disposal.
- **Runtime wrapper (spawns a binary):** binary discovery → one command → output parsed →
  error path → process cleanup.

Only after the vertical slice works should you add optimization, batching, persistence,
lookahead, caching, or additional UI. Layering polish onto an unproven slice just means the
eventual failure is harder to localize.

## 5. Four testing layers — don't call a feature done from one layer alone

1. **Static/type/build** — imports, types, package metadata, build output, `exports`, generated
   client entry, required files.
2. **Focused unit/regression tests** on the smallest bug-prone contracts specifically:
   - schema accepts/rejects the expected input shape,
   - a partial config update preserves unrelated values (a real, previously-shipped bug — see
     `case-study-lessons.md`),
   - a failure state remains observable until its cleanup TTL fires, and is not deleted early,
   - a disposer actually removes its registration (reload twice, confirm no duplicate),
   - a spawned child process is actually killed on disposal, not just requested to exit.
3. **Disposable profile/integration** — install into a temporary profile via `--dump-config`
   (config-only, no boot) before ever risking the user's primary profile.
4. **Live end-to-end** — the real feature in the real carrier. Anything requiring an actual
   browser gesture (microphone permission, audio output, tab-close handling, drag/drop, visual
   inspection) must be explicitly labeled as human/browser-verified, not inferred from an HTTP
   200 or a headless mock. "The server responded" and "a human can actually use this" are
   different claims — don't let the first one stand in for the second.

## 6. Error-path engineering

For every asynchronous feature, define the state machine *before* coding it:

- `idle → starting → active → success`
- `idle → starting → failure → observable error → cleanup`

Do not delete failure state before the consumer has a reliable chance to observe it. If polling
or long-polling is involved, explicitly define: the success response, the empty/terminal
response, any transient state, the error response, "job disappeared," timeout, client
abandonment, retry behavior, and cleanup TTL. This exact gap — "the host failed, but the client
only ever saw an empty/gone response" — is a recurring, previously-real bug class (see
`case-study-lessons.md` and `webui-client-patterns.md` §3). Prefer injectable TTLs in
testable queue/job systems, and `unref()` timers so cleanup doesn't accidentally keep the
process alive. Don't mask a specific, safe-to-show error behind a generic "request failed."

## 7. Configuration discipline

Treat configuration as a state-preservation problem, not just a validation problem. Every config
mutation path needs at least this regression test: set field A, change field B only, read the
config back, confirm A survived unchanged. Also test defaults, invalid values, missing optional
values, persistence across a restart, and — if a selectable item (a chosen model, a chosen voice)
can be removed out from under a saved config — the fallback behavior.

## 8. Runtime/process/resource discipline

Any plugin that starts a process, watcher, server, or background worker must be able to show:
it starts exactly once even under duplicate activation, its failure is observable, it exits
cleanly on disposal with no orphan child, temp files are cleaned up, and restart/re-enable is
safe and idempotent under repeated testing. For an external binary dependency specifically,
record: the exact executable/source, required companion data files (and an integrity check
deeper than "the top-level executable exists" — see the Piper install bug in
`case-study-lessons.md`), invocation arguments, exit-code/stderr behavior, and offline behavior.
Don't silently substitute a different runtime because it's easier to install — that's an
architectural change, and it belongs in the changelog, not buried in a "quick fix."

## 9. Security review before release

For every plugin, answer concretely: what can it read, what can it write, what processes can it
start or kill, what network hosts can it reach, what credentials can it access, can a
model-triggered tool call reach privileged behavior, is user input validated before it touches a
shell/network/filesystem call, can a browser request reach privileged host behavior without an
authorization check, and is cleanup guaranteed on unload? Keep model-callable tools narrow — "one
tool that can run arbitrary commands" is a specific, deliberate design decision requiring its own
sign-off, not a default. The MCP-bridge case study in `architecture.md` §4 is the reference
example for keeping credentials host-side and giving the browser only a `loopback`-scoped RPC
route.

## 10. Resilience when a model (you) is doing the building

If a tool call, terminal command, or your own turn gets interrupted mid-task: don't blindly
repeat it. Read durable state/logs first, probe the actual process/port/filesystem state, compare
expected side effects against actual ones, and resume from the first genuinely-unproven step —
`persist → probe → inspect → reconcile → continue`. Before a risky action (restarting DSH,
changing profile composition, replacing an installed package, a long build/download, a
destructive migration), write the current state and the exact next action to disk first, so an
interruption doesn't erase the evidence of where you were. Keep commands idempotent where
practical. After two failures of the same command, stop broadening blindly — read the actual
error and change strategy, or report the blocker.

## 11. Definition of done

A plugin is not done merely because it compiles. Before calling it finished, confirm:

- **Contract** — the API was verified from source, not memory; the extension seam is identified;
  dependencies and host/client boundaries are explicit.
- **Implementation** — the vertical slice works; config is validated; cleanup/disposal is
  implemented; error states are observable; there are no unnecessary globals or background loops.
- **Tests** — all four layers from §5 passed, with browser-only items explicitly marked
  human-tested or not-yet-tested (never silently assumed).
- **Distribution** — a clean install succeeds from a disposable location; package
  metadata/exports/client-entry/bundle-patch are internally coherent; the compatibility range is
  documented; uninstall/rollback is documented and actually works.
- **Evidence** — the exact target DSH version and plugin version/commit, which source
  files/symbols were checked, test results, known limitations, and the date of verification are
  all written down somewhere durable. Never convert a `PARTIAL` or `UNKNOWN` result into `PASS`
  by inference — an untested claim stays labeled as untested.

## 12. A closing report, written to disk, not just to chat

At the end of a build/debug task, write down: what plugin/version, target DSH version and
profile, the host/client/shared architecture, the concrete API evidence used (package → file →
symbol → why), what changed and why, the test results per layer above with PASS/PARTIAL/BLOCKED,
known risks (compatibility/runtime/security/distribution), the rollback procedure, and the next
action if anything is unresolved. This is evidence for the next person (or the next session of
you) to pick up from — not a summary written for its own sake.

**One-line operating rule:** never ask "what did the old tutorial say?" first — ask "what does
this exact DSH build expose right now, and what evidence proves it?"
