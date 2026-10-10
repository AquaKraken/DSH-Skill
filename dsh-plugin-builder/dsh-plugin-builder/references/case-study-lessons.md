# Case-study lessons from real plugin builds

Two contrasting real plugins inform this file: a large, complex host+browser voice plugin
(local speech-to-text + text-to-speech, no cloud dependency, Windows-only) and a small,
single-purpose notification plugin (a completion chime with a settings card). Together they
show both ends of the complexity spectrum and the concrete mistakes that separate a plugin that
*looks* finished from one that actually is — which is the bar to beat, not just match.

## What the small plugin gets right (copy this for anything simple)

A minimal, well-scoped notification/chime-style plugin has exactly two UI surfaces and no host
state machine at all:

1. A **Settings card** (`settings.section`) for picking an audio file (uploaded to the host over
   a same-origin JSON route, served back from a plugin-owned static route), previewing it,
   setting volume, and toggling enabled/interrupt/error behavior — plain `fetch()` to the
   plugin's own HTTP API, no session or RPC machinery involved.
2. A **zero-render detector** mounted into `conversation.session.header.utilities` (session
   scope) that watches conversation state and fires the sound when a turn finishes — no visible
   UI of its own most of the time.

The lesson: don't build host-side state machines, job queues, or streaming protocols for
something that's fundamentally "play a static sound on an event." Match the plugin's mechanism
to the actual complexity of what it does — the voice plugin below needs a queue and a chunk
handoff because it does real,slow, stateful work; a chime plugin doing either would be over-
engineering that adds failure surface for no benefit.

## What the complex plugin's architecture looked like, end to end

A local-only voice plugin (STT via a Windows Whisper CLI wrapper, TTS via a legacy prebuilt
Piper binary, no cloud API, no Docker, no Python runtime) ended up with this module shape on the
host side: a config module, a runtime-manager (spawns/monitors the STT/TTS binaries), a
model-manager and voice-catalogue/downloader (for picking and fetching models), a diagnostics
module (surfaces "is Whisper installed / is the right voice present" to the UI), the STT/TTS
implementations themselves, a synthesis **queue**, and a **chunk-handoff** object bridging host
synthesis to browser playback (see `webui-client-patterns.md` §4 for that pattern in detail). On
the browser side: a mic button, a speaker/playback button, an auto-speak watcher, and a settings
card — each a focused component rather than one monolithic panel.

That module boundary (config / runtime-manager / model-manager / diagnostics / stt / tts-queue /
client — each a separate small file) is worth reusing directly for any plugin that wraps a local
binary or long-running subprocess: it keeps "is the runtime even installed" (diagnostics)
cleanly separate from "is it currently doing work" (the queue/runtime-manager), which is exactly
the separation that made the bugs below tractable to find and fix in isolation.

## Concrete bugs worth designing around from day one

These aren't hypothetical — each was a real, found-and-fixed defect in the complex plugin, and
each is a specific instance of a `design-principles.md` rule:

- **The missing-runtime error was silent from the client's point of view.** When the TTS binary
  wasn't installed, the synthesis request still returned success (`202`/job-id), the job then
  failed inside the queue, and the queue *immediately deleted the failed job* before the
  browser's next poll could see it — so the browser just saw "job gone" with no explanation.
  Fix: keep a failed job in an explicit `error` state with a real message for a short,
  injectable TTL (an `unref()`'d timer) before removing it, and have the polling route check for
  that state before falling back to its normal "not found" response. This is
  `design-principles.md`'s "background job that deletes its own error state" pitfall, verbatim.
- **A partial settings update could wipe unrelated persisted fields.** Sending
  `{"playbackSpeed": 1.15}` could silently erase an already-picked voice/model selection, because
  the handler sanitized the *whole* merged config and persisted all of it back, not just the
  field that was actually sent. Fix: persist only the keys present in the incoming patch (see
  `webui-client-patterns.md` §5 for the exact pattern). This is worth a **dedicated regression
  test** — a "send field A, then read back field B, confirm B is unchanged" test — because it's
  the kind of bug that passes every manual smoke test and only shows up once two different UI
  controls save independently in the wild.
- **A "no first chunk yet" response was ambiguous with "the job doesn't exist."** Both cases
  returned the same empty/terminal signal to a browser poll, which could leave the browser
  waiting forever if the ambiguity resolved the wrong way. Fix: give the handoff object an
  explicit liveness predicate (`hasJob(id)`) the polling route consults, and add a watchdog that
  auto-releases a published-but-unacknowledged chunk if the browser side disappears (a closed
  tab, a network drop) instead of leaving the host waiting on an ack that will never come.
- **`Copy-Item -Force` is not a safe way to install a deep asset tree on Windows.** A Piper-style
  TTS dependency ships hundreds of small data files (phonemization tables) alongside the binary;
  a shallow recursive copy silently installed only a small subset, leaving something that looked
  installed (the `.exe` was there) but failed at runtime because the data tree was incomplete.
  Fix: use `robocopy /E` (or an equivalent true-recursive copy) for any deep asset directory, and
  check for a known-present file deep in that tree as an install-integrity sentinel — don't
  consider a runtime "installed" just because its top-level executable exists.
- **Editing the source tree does not update what's actually running**, under a profile that uses
  a hoisted pnpm linker: the installed plugin under
  `$DSH_HOME/profiles/<name>/node_modules/<plugin>/` is a real directory copy, not a symlink back
  to the development source. Every source change needs an explicit re-sync (or reinstall) before
  a live test can reflect it — a "I edited the file but nothing changed" report is very often
  just this, not a real bug in the edit itself.
- **A disposable secondary profile/port is the right way to test something risky.** Rather than
  repeatedly restarting the user's primary DSH instance while iterating on a fix, spinning up a
  throwaway profile on an alternate port (e.g. `3099` alongside the default `3080`) for live
  verification, then discarding it, kept iteration fast and the primary instance stable. This
  pairs naturally with `--dump-config` from `SKILL.md` Step 2 — check the config is right first,
  *then* spend a disposable live boot confirming runtime behavior.

## What "better than a typical plugin in the wild" concretely means

Given the FAQ pitfalls in `design-principles.md` and the ecosystem's own tooling (a daily
compat-CI that checks exactly three things: declared peer ranges, a real install, and config
assembly), a plugin that wants to actually earn a green compatibility badge and hold up over
time should, at minimum:

- Pass all three of those compat-CI layers itself before submitting anywhere (dry-run them
  locally: `npm view <pkg> peerDependencies engines`, a real `dsh plugin --profile <tmp> add`,
  and `--dump-config` on that throwaway profile).
- Have a regression test for every bug class above that applies to it (partial-update
  persistence, if it has settings; job-error visibility, if it has an async queue).
- Ship a diagnostics surface (even a simple one) if it wraps an external runtime/binary, so "is
  this actually installed and working" is answerable from the UI instead of requiring a support
  thread to debug.
- Document its exact verified `@deepseek-ai/dsh-*` version set and the date it was checked, per
  `distribution.md` §6 — this is the single cheapest thing that separates a plugin that still
  works after the next DSH pre-release from one that silently doesn't.

## A third case study: `@sugarforever/dsh-mcp-apps` — what a production-quality plugin looks like

Unlike the two case studies above (reconstructed from session logs), this one is a real,
currently-published, MIT-licensed, tested, CI-published plugin — the strongest evidence tier
this skill draws on. It's worth studying end to end as the bar for "finished":

- **Test suite included, and it tests the real thing.** Its own description: the integration
  test starts a *real* stdio MCP server and verifies discovery, tool execution, structured
  output, resource reading, and teardown — not a mocked stand-in for the hard part.
- **Modern, tokenless publishing.** GitHub Actions + npm Trusted Publishing via GitHub OIDC,
  triggered by a GitHub Release whose tag must match the published package version exactly (a
  mismatch fails *before* publishing) — see `distribution.md` §6.
- **Documented limitations, not silence.** Its own README lists exactly what it doesn't do yet
  (one plugin instance per MCP server; a server's UI-tool list changing requires a client
  refresh; no headless/ACP embedded UI surface) — this is what separates "documented scope" from
  a user discovering a limitation the hard way.
- **A stated, load-bearing security boundary.** "The browser never receives the URL, command,
  headers, environment, or credentials" is a specific, falsifiable claim about the architecture,
  not a vague reassurance — and it's true by construction, because the credentials never cross
  into any code that ships to the client half.
- **A named architecture diagram in the README**, not just a description in prose — worth
  copying as a habit for any dual-half or bridge-shaped plugin: it makes the host/client/external
  boundary immediately legible to the next person who opens the repo.
- **Its own version pinning is the single best "don't copy blindly" example this skill has** —
  see `distribution.md` §3. A real, working, recently-published plugin pinned to an older
  `@deepseek-ai/dsh-*` line than the registry's current pre-release tag, which is a legitimate
  choice, not a bug — but it is exactly the kind of number a future plugin author would otherwise
  copy uncritically from "a real working example."
