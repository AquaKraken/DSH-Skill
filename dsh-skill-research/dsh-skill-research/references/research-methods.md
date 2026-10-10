# Research methods — use more than one

A strong DSH research pass mixes methods rather than browsing one page and stopping. None of
these is "the" method — pick whichever combination reaches the evidence strength
(`evidence-and-proof.md` §2) the claim actually needs.

## A. Official web research

Search the DSH repository/docs for the concept and its current symbol, not just its general
name. Targeted searches beat generic ones: the exact API/service name, the exact package name,
`dsh.client`, `dsh.bundle`, `cordis.patch.yml`, `inject`, `ctx.effect`, `ctx.on`, current skill
roots, current CLI help text. Capture exact source links, paths, symbols, and a version/date for
each — a search result without a captured source is not reusable evidence.

## B. Direct repository/source inspection

When a contract matters, read the implementation or type definition around the exact symbol —
don't accept a README's example when the current source contradicts it. Look specifically for:
export shape, argument/return types, dependency injection, disposal behavior, error semantics,
feature gates, configuration schema, the client/host boundary, and any test that exercises the
behavior.

**Practical fetch mechanics:** `web_fetch` can only open a URL that already appeared in a
search/fetch result or the user's message — it refuses a plausible-looking constructed URL. Two
ways around that: search first, then fetch the returned link; or, with shell network access,
fetch `raw.githubusercontent.com` directly, since it isn't subject to `api.github.com`'s low
anonymous rate limit (which exhausts almost immediately in a research session):

```sh
for branch in main master; do
  curl -s -o /dev/null -w "%{http_code}\n" \
    "https://raw.githubusercontent.com/OWNER/REPO/$branch/README.md"
done
curl -s "https://raw.githubusercontent.com/OWNER/REPO/main/src/index.ts"
```

Probe with a HEAD-only request (`-o /dev/null -w "%{http_code}"`) before fetching full content to
avoid wasted round-trips on a wrong path guess.

## C. Current precedent search

Find one in-repo example and, where possible, one *maintained, independently-authored* external
plugin using the same mechanism. Compare their manifest, entry point, dependency declarations,
bundle patch, client declaration, runtime registration, tests, and install instructions. A single
precedent is evidence of *a* pattern, not proof every plugin should copy it unchanged — two or
three independent implementations agreeing is materially stronger than one, because it rules out
"this one author's idiosyncrasy" as the explanation. This is how a pattern earns promotion from
🟡 to 🟢 in a Skill's own text.

## D. Live DSH CLI probe

When the environment allows it, use the real, installed CLI rather than assuming flags from an
older tutorial:

```text
dsh --help
dsh plugin --help
dsh plugin list
dsh --version
node --version
pnpm --version
dsh --profile <name> --dump-config
```

Record stdout, stderr, and exit status for anything load-bearing — not just "it seemed to work."

## E. Local source checkout

For source-level proof with a reproducible anchor:

```sh
git remote -v
git rev-parse HEAD
pnpm install
pnpm run build
```

Then run the narrowest relevant test or scratch example, and record the exact commit hash
alongside the finding. The purpose is reproducibility — "verified against commit `abc123`" is
falsifiable; "I opened the repository" is not.

## F. Disposable-profile experiment — a 7-step proof ladder

Use an isolated DSH home/profile for any installation claim, and prove each rung separately
rather than treating one success as proof of the rest:

1. the package can be resolved,
2. the bundle/patch is discovered,
3. the profile composition is valid,
4. the process actually boots,
5. the capability loads,
6. the capability works,
7. removal/rollback leaves the profile usable.

**Never treat `--dump-config` alone as boot proof when module resolution or import is actually in
question** — config assembly and a successful boot are different claims, and conflating them is
one of the most common false positives in this kind of research.

## G. End-to-end behavioral test

Follow the real user path rather than a proxy for it: `user action → client → host/API →
service/tool → result → client rendering`. Capture enough evidence to distinguish a genuinely
working route from a mock or a stale cached state. **For browser features specifically, an API
test does not prove the UI is visible or usable** — mark anything requiring an actual browser
gesture (a permission prompt, audio output, drag/drop, visual layout) as needing separate
human/browser verification, and don't let a passing API call stand in for it.

## H. Controlled fault injection

Deliberately break one dependency or capability in a disposable environment and observe the
failure, rather than only ever testing the happy path:

- remove or rename a runtime binary,
- supply an invalid config value,
- disconnect a dependency mid-run,
- install without a required peer,
- call an endpoint after its resource is disposed,
- force a missing package resolution.

The goal is discovering whether the failure is immediate or delayed, visible or silent, and
recoverable or fatal — three independent axes, and a plugin can be right on some and wrong on
others. This is the method most likely to be skipped, and the one most likely to surface exactly
the class of bug that only shows up after a plugin has already been called "done" (see
`dsh-plugin-builder`'s `case-study-lessons.md` for several real bugs of exactly this shape,
found this way after the fact rather than by design).

## I. Archive / session-log forensics

**Often the single highest-value method available, and the most commonly skipped.** DSH agents
write a native session-transcript format (`session.v3.jsonl` — newline-delimited JSON, one event
per line) capturing every real tool call, every command's actual output, and every environment
probe from a genuine live run. A user-provided `.rar`/`.zip` "session export" is ground truth
about a real installation, not a description of one — don't assume the archive's filename
describes its contents; open it first.

```sh
apt-get install -y unrar-free   # or: unar          — .rar often needs an extractor installed
unrar x -o+ export.rar workdir/ # or: unzip -o export.zip -d workdir/

python3 -c "
import json, collections
c = collections.Counter()
for line in open('session.v3.jsonl'):
    c[json.loads(line).get('type')] += 1
for k, v in c.most_common(): print(v, k)
"
```

Prioritize `tool/call` / `tool/result` events (the actual commands and actual output — real
paths, real env vars, real error messages) over `assistant/message` events (the agent's own
*interpretation* of those results) when both are available. Grep for what you need rather than
reading linearly:

```sh
grep -o '"DSH_HOME[^,}]*' session.v3.jsonl | sort -u
```

This method has twice surfaced ground truth no other source mentioned at all: a real plugin's
complete bug list and Windows install gotchas from one archive, and DSH's entire separate
native-skill-persistence mechanism (directory, loader plugin names, hot-reload behavior) from a
second, unrelated one. Treat any future session-log archive the same way, unprompted.

## J. Video research

Text search rarely surfaces a specific video's content directly. For a screen-recorded tutorial,
scene-change detection usually finds too few frames (slow scrolling isn't a "scene change"):

```sh
ffmpeg -i video.mp4 -vf "select='gt(scene,0.25)',showinfo" -vsync vfr scene_%03d.png
```

Fall back to uniform-interval sampling, then batch frames into contact sheets instead of viewing
each individually — this turns 30+ view calls into 4–6:

```sh
ffmpeg -i video.mp4 -vf "fps=1/12,scale=960:540" frames/f_%03d.png
montage frames/f_001.png frames/f_002.png frames/f_003.png \
        frames/f_004.png frames/f_005.png frames/f_006.png \
  -tile 3x2 -geometry 960x540+2+2 -label '%f' sheet_01.png
```

Re-extract any sheet frame that shows real code/terminal text at full original resolution before
trusting a reading of it — the downscaled sheet is for triage, not for reading small text. Tier a
video's own content per-segment, not as a whole: a slide's simplified pseudocode and the same
video's on-screen real repository are different evidence tiers even though they're the same
source (`evidence-and-proof.md` §5 walks through exactly this case).
