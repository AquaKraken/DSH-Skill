# Case-study lessons from real plugin builds

Three contrasting real DSH plugins — a small notification chime, a complex local host+browser voice plugin (STT/TTS), and a production CI-published MCP bridge (`@sugarforever/dsh-mcp-apps`) — show how to right-size architecture and avoid recurring defects.

## 1. Small single-purpose plugin (copy this for simple tasks)

A completion-chime plugin needs only two UI surfaces and **no host state machine**:
1. A **Settings card** (`settings.section`) to upload/preview an audio file, set volume, and toggle enabled/error behavior over plain same-origin routes.
2. A **zero-render watcher** in `conversation.session.header.utilities` that listens to conversation completion and plays the sound.

**Lesson:** Match mechanism to real complexity. Do not build job queues or streaming protocols for static event reactions.

## 2. Complex local-binary dual-half plugin (voice STT/TTS)

A local Windows Whisper + Piper voice plugin cleanly separated host concerns into small modules: `config`, `runtime-manager` (subprocess lifecycle), `model-manager` / voice downloader, `diagnostics` ("is runtime/voice actually installed?"), `stt`, `tts-queue`, and `chunk-handoff` — paired with focused browser components (mic button, speaker button, auto-speak watcher, settings card).

Separating **diagnostics** from **runtime execution** made every real bug below straightforward to isolate and fix:

- **Silent missing-runtime failure:** TTS request returned `202`, failed inside the queue, and immediately deleted the job before the next poll — so the browser saw "job gone" with no error.
  *Fix:* Keep failed jobs in an explicit `error` state with an `unref()`'d TTL timer; check `error` before returning "not found".
- **Partial settings update wiping unrelated fields:** Sending `{"playbackSpeed": 1.15}` sanitized and re-persisted the full merged object, silently resetting the chosen voice/model.
  *Fix:* Persist **only** the keys present in the incoming patch, and guard with a dedicated regression test ("set A, patch B, confirm A unchanged").
- **Ambiguous "no chunk yet" vs "job gone":** Both returned empty responses.
  *Fix:* Add `hasJob(id)` liveness checks plus an ack watchdog that releases unacknowledged chunks if the tab closes.
- **Shallow Windows asset copy (`Copy-Item -Force`):** Piper ships hundreds of nested phonemization data files; shallow copy left `.exe` present while data was missing.
  *Fix:* Use `robocopy /E` (true recursive copy) and verify a deep sentinel file, not just top-level `.exe` existence.
- **Source vs. installed copy drift:** Hoisted `pnpm` profiles copy plugin directories rather than symlinking. Always re-sync/reinstall after editing source before testing live.
- **Disposable profile on an alternate port:** Test risky changes in a throwaway profile on a secondary port (e.g. `3099` alongside `3080`) after `--dump-config`, then discard it.

## 3. Production bar: `@sugarforever/dsh-mcp-apps`

What separates a shippable community plugin from a prototype:
- **Real integration tests:** Launches an actual stdio MCP server and tests discovery, tool execution, structured output, resource reads, and teardown (not mocks for the hard part).
- **Tokenless OIDC publishing:** GitHub Actions + npm Trusted Publishing (tag-locked to `package.json` version; critical as npm restricts bypass tokens in Aug 2026 / Jan 2027).
- **Explicit documented limitations:** States upfront what is unsupported (one instance per server, refresh needed on tool-list change, no headless/ACP UI) instead of leaving users to discover gaps.
- **Load-bearing security boundary:** Browser never receives server URLs, commands, headers, env vars, or credentials — only a `loopback`-scoped RPC route.
- **Compat-CI dry-run:** Passes peer-range inspection, clean disposable `dsh plugin add`, and `--dump-config` locally before submitting to `dsh-suite` / `awesome-dsh-plugins`.
- **Dated compatibility record:** Pins and documents exact verified `@deepseek-ai/dsh-*` versions + date (and reminds readers not to copy pins blindly without checking `npm view <pkg> dist-tags`).
