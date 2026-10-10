# Case study: how `dsh-plugin-builder` was actually built

A real, step-by-step account of the research trail behind a prior skill, including the dead ends
and the corrections. Read this once before your first research task — it's the fastest way to
internalize the whole methodology, because it shows the process producing *wrong* intermediate
conclusions and then correcting them, which a clean summary would hide.

## Starting materials

A user handed over, across several turns, not a clean brief but a pile of raw material:

1. An uploaded `.rar` archive (an "O-Sound" DSH voice-plugin project export).
2. A YouTube link to a DSH plugin-development tutorial video.
3. Two named repos: a community tutorial book and the official DSH repo.
4. A garbled natural-language request ("make an skill ... use O-shound.rar as referance ... make
   it fiture proom ... look other dsh plugins ect do it better").
5. Later, an uploaded video file (the tutorial, downloaded rather than just linked).
6. Later still, a competing draft skill authored by a different AI (ChatGPT), with an explicit
   ask to reconcile and overhaul.
7. Later again, a *second* session-log archive, unprompted by any specific question — just handed
   over as "here."

None of this arrived as a tidy spec. The first real step was simply **figuring out what was being
asked** — the request was ambiguous enough that the correct move was to start extracting the
provided materials rather than asking a clarifying question, since the materials themselves
resolved most of the ambiguity once opened.

## Step 1 — Archive forensics on the first `.rar`

```sh
unrar x -o+ O-shound.rar extracted/
```

This did **not** contain the plugin's source code, as its filename suggested it might. It
contained several `session.v3.jsonl` transcripts, a handful of markdown "handoff" documents (a
prior agent's own continuation notes to itself), and two loose `.js` files. Reading the largest
handoff doc first (944 lines) gave a complete architectural picture of a real, complex DSH plugin
— module breakdown, real bugs found and fixed, real Windows install gotchas — none of which
would have been guessable from the plugin's name alone. This was tier 2 evidence
(`evidence-and-proof.md`), and it ended up seeding an entire reference file
(`case-study-lessons.md` in the resulting skill).

**Lesson:** open the archive before forming any hypothesis about what it contains. The filename
and the user's description of it were both misleading about its actual contents.

## Step 2 — The community tutorial repository

A web search for the named repo (`whyihaveyou/dsh-plugin-tutorial`) didn't return its raw content
directly, but did confirm the repo existed and was the right one. From there:

```sh
curl -s https://raw.githubusercontent.com/whyihaveyou/dsh-plugin-tutorial/main/README.md
# then, once the doc structure was visible in the README:
for f in 00-tldr 01-plugin-model 02-plugin-shapes 03-design-principles \
         04-debugging 05-distribution 06-faq 07-skins 08-publish 09-presets; do
  curl -s "https://raw.githubusercontent.com/.../docs/en/$f.md" -o "tutorial/$f.md"
done
```

This is tier 6 evidence — useful for structure and terminology, treated as a hypothesis to
confirm rather than a settled fact, which mattered later when one of its claims (a method name)
turned out to disagree with a real repo's source (see Step 5).

## Step 3 — Live registry verification

Rather than trusting any source's stated version numbers, a direct registry query was run for
every relevant package:

```sh
for pkg in "@deepseek-ai/dsh" "@deepseek-ai/cordis" "@deepseek-ai/dsh-tools" \
           "@deepseek-ai/dsh-session" "@deepseek-ai/dsh-client-runtime" \
           "@deepseek-ai/dsh-client-ui-slots" "@deepseek-ai/dsh-base" \
           "@deepseek-ai/dsh-web-app" "create-dsh-plugin"; do
  curl -s "https://registry.npmjs.org/$pkg" | python3 -c "import json,sys; d=json.load(sys.stdin); print(d.get('dist-tags'))"
done
```

This surfaced a systematic pattern (most `latest` tags stale at `0.0.1-rc.1`, `next` at
`0.1.7-rc.2`) — and one real exception (`@deepseek-ai/cordis`, where `latest` was *ahead* of
`next`). A blanket "always use `next`" rule, which would have been the tempting shortcut, would
have gotten that one package wrong. This is why the resulting skill's rule is "check dist-tags
per package," not "pin to `next`."

## Step 4 — Video research

The uploaded video (a 429-second screen-recorded tutorial) was mostly slow scrolling, not hard
cuts — scene-change detection at a 0.25 threshold found only 12 frames over 7 minutes, too sparse.
Uniform sampling every 12 seconds (36 frames) plus `montage`-built contact sheets (6 frames per
sheet, 6 sheets total) made the whole video reviewable in 6 view calls instead of 36. One sheet
showed a real repository (`sugarforever/dsh-mcp-apps`) on screen; that specific frame was
re-extracted at full resolution to actually read the code shown, rather than trusting the
downscaled sheet.

## Step 5 — The contradiction, and resolving it

The same video's own opening slide showed simplified pseudocode using `ctx.tools.add(...)`; the
real-repository segment, ~3 minutes later, showed `ctx.tools.register(...)`. Rather than silently
picking one, both were tiered explicitly (slide = tier 7, on-screen real repo = tier 4), the
tutorial book (tier 6) and a direct raw-fetch of that repo's actual source (tier 4, fetched
independently to confirm the frame was read correctly) were both checked, and both agreed with
`register`. The resolution — and the fact that a single video produced evidence at two different
tiers — was written into the final skill as an explicit worked example of the authority-order
principle, rather than just quietly using the correct one. (This is the same example given in
`evidence-and-proof.md`.)

## Step 6 — Reconciling a competing draft

A user-supplied, ChatGPT-authored draft skill arrived mid-project with an explicit ask to
overhaul. It was read in full rather than skimmed or dismissed, and split into two independent
axes per `evidence-and-proof.md`:

- Its **process framework** — authority order, a no-fabrication gate, four testing layers, a
  Definition of Done, a security-review checklist, resilience rules for interrupted work — was
  genuinely strong and largely version-agnostic. It was kept, adapted into the project's own
  voice and structure, and became its own reference file
  (`verification-and-engineering-discipline.md`).
- Its **concrete facts** — specific version numbers among them — were treated as tier 6 claims to
  re-verify, not accept. Re-running Step 3's registry query against its stated versions is what
  surfaced the three-way discrepancy described there (tutorial book's number vs. the draft's
  number vs. the live registry's actual current tag) — a genuinely useful finding that came
  *from* refusing to simply trust a plausible-sounding draft.

## Step 7 — A second, unprompted archive

Well after the skill was believed complete and already handed off for use, a second session-log
archive arrived with no specific question attached — just "here's another one." Rather than
treating it as unrelated, it was opened the same way as Step 1's archive, on the assumption that
any DSH session transcript is likely to contain ground truth worth extracting:

```sh
unzip -o dsh-session-*.zip
python3 -c "
import json, collections
c = collections.Counter()
for l in open('session.v3.jsonl'): c[json.loads(l)['type']] += 1
print(c)
"
```

This turned out to be the *installation* of the very skill this project had produced, run inside
a real DSH agent — and it revealed something no prior source had mentioned: DSH has a **separate,
simpler skill-persistence system** (`$DSH_HOME/skills/`, one folder per skill, loaded by
`dsh-skill`/`dsh-tool-skill`/`dsh-skill-filesystem`), entirely distinct from the Cordis
plugin system the whole rest of the project had focused on — plus a self-modifying
`dsh-evolve` skill-lifecycle plugin, and confirmation that skills hot-load into the live catalog
without a restart. Extracting `tool/call`/`tool/result` events (not just reading the agent's own
prose summary) surfaced the exact real path and the exact real error the agent hit along the way
(a double-nested folder from extracting a zip whose own root already matched the destination
folder name) and how it was fixed.

**Lesson:** an unprompted, unexplained archive is still worth full forensic treatment. It
produced genuinely new, previously-undocumented ground truth — twice now, across two unrelated
archives from the same user — which is exactly the pattern `research-methods.md` §1 generalizes
from.

## What this trail demonstrates, generalized

- Open every provided archive fully before forming a hypothesis about its contents.
- Prefer a direct raw-fetch or a live registry/CLI query over trusting any single source's
  self-description.
- Tier every claim individually, even within one source, and especially within one video.
- Split a prior draft into "process" (often reusable as-is) versus "facts" (always re-verify).
- Treat a second, unexplained data dump as an opportunity, not noise — mine it the same way as the
  first.

## A second, independent account — the same methodology, converged on separately

A second draft (origin unconfirmed — supplied by the user without attribution) reported its own
construction in a self-reference section, produced independently of the process described above.
Treating that self-report as one more source to tier rather than accepting it at face value: its
process claims are themselves Claims (self-reported, tier unknown), but they're independently
useful as **corroboration of the methodology**, because a second, unrelated effort converged on
nearly the same discipline without copying it — atomic research questions before browsing, a
source-authority hierarchy with a date rule, mixing multiple research methods rather than
stopping at one, validating the produced Skill itself rather than only its inputs, and even the
same closing move of documenting its own construction as a worked example.

That draft's self-report also included one honestly-flagged limitation worth keeping as a
modeling example of its own: it stated plainly that a supplied video URL couldn't be fetched in
its environment, and that it therefore treated the video as "a historical lead" rather than
claiming transcript-level verification from it. That's the correct move when a method is
unavailable — state the gap explicitly (it becomes an "Unresolved" or low-tier item per
`evidence-and-proof.md`) rather than either skipping the source silently or inventing content
from its title. It's also a direct illustration of why method availability varies by
environment: the same video, fetched successfully in a different session via frame extraction
(`research-methods.md` §J), produced real evidence the other attempt explicitly couldn't reach —
neither outcome was a mistake; they were two different environments with two different
capabilities, both handled honestly.

**The generalizable takeaway:** when two independent efforts (different models, different
sessions, different available tools) converge on substantially the same research discipline for
the same fast-moving, poorly-documented ecosystem, that convergence is itself decent evidence the
discipline is tracking something real about what DSH research actually requires — not an
artifact of one particular approach's idiosyncrasies. That's E5 (independent cross-check) applied
to the methodology itself, not just to a fact the methodology produced.
