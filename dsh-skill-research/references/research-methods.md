# Research methods — use more than one (updated 2026-12-05)

Mix methods rather than stopping after one search. Pick whichever combination reaches the evidence strength (`evidence-and-proof.md` §2) the claim actually needs.

## A. Official web research
Search `deepseek-ai/deepseek-harness` and `deepseek-harness.github.io/deepseek-harness/` for exact symbols (`defineTool`, `dsh.client`, `dsh.bundle`, `cordis.patch.yml`, `ctx.skills`, `thresholdChars`). Capture exact URLs, file paths, symbols, and dates.

## B. Direct repository/source inspection
Read implementation and `.d.ts` types around the exact symbol; never trust a README when source contradicts it. Fetch `raw.githubusercontent.com` directly when shell network access is available (avoids `api.github.com` anonymous rate limits); probe with HEAD (`curl -s -o /dev/null -w "%{http_code}\n"`) before full download.

## C. Current precedent search
Compare one official in-repo example against one maintained, independently authored external plugin (`dsh-plugin` GitHub topic, `dsh-suite`, `awesome-dsh-plugins`). Two independent implementations agreeing is much stronger than one — this is how a `🟡` pattern earns promotion to `🟢`.

## D. Live DSH CLI & Creator mode probe
Run against the real installed environment rather than assuming flags from tutorials:
```text
dsh --version && node --version && pnpm --version
dsh --help && dsh plugin --help && dsh plugin list
dsh --profile <name> --dump-config
```
Inside DSH 0.2.x Web UI, **Creator mode** provides read-only runtime inspection (`cordis_inspect` for live Service signatures, event dispatch modes, mounted `packageDir`, and `runtimeSlots.listSubTree` for active UI slot names). Record stdout, stderr, and exit codes.

## E. Local source checkout
Anchor source-level proofs to a reproducible commit (`git rev-parse HEAD`), run `pnpm install && pnpm run build`, and execute the narrowest relevant test.

## F. Disposable-profile 7-step proof ladder
Prove each rung independently in an isolated `$DSH_HOME` / profile:
1. Package resolves.
2. Bundle/patch is discovered.
3. Profile composition is valid (`--dump-config`).
4. Process boots cleanly.
5. Capability/plugin activates (not stuck `PENDING`).
6. Capability works end to end.
7. Removal/rollback leaves the profile healthy.

**Never treat `--dump-config` alone as boot proof** when module resolution or runtime imports are in question.

## G. End-to-end behavioral test
Follow the full user path: `user action -> client -> host/RPC -> service/tool -> result -> client render`. For browser features, an API 200 does not prove UI visibility or browser-gesture behavior — mark human/browser-only checks explicitly.

## H. Controlled fault injection
Break one dependency deliberately in a disposable environment (remove binary, pass invalid config, drop dependency mid-run, call after disposal, omit peer) and record three axes: **immediate vs. delayed**, **visible vs. silent**, and **recoverable vs. fatal**.

## I. Archive / session-log forensics
DSH writes native session transcripts (`session.v3.jsonl`) capturing exact `tool/call` and `tool/result` events. Always open user-provided `.rar`/`.zip` exports before assuming what they contain.
- **RAR5 extraction fallback (Linux sandboxes without `unrar`/`7z`):** If `unrar`, `7z`, and `unar` are absent, check for `/usr/lib/x86_64-linux-gnu/libarchive.so.13` and extract RAR5 natively via Python `ctypes` (`archive_read_support_format_all` + `archive_read_open_filename`).
- Prioritize `tool/call` / `tool/result` over `assistant/message` prose summaries, and count/grep event types with Python rather than reading linearly.

## J. Video research
For screen-recorded tutorials, uniform frame sampling (`ffmpeg -i video.mp4 -vf "fps=1/12,scale=960:540" frames/f_%03d.png`) batched into contact sheets beats scene-change detection on slow scrolling. Always re-extract code/terminal frames at full resolution before reading symbols, and tier each video segment separately (slides = tier 8; on-screen real repo = tier 5).
