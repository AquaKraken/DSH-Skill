# Updating an existing skill with new data

A skill isn't finished when it's first written — it's finished when it stops needing updates,
which for anything DSH-related is rarely. This is the workflow for taking a **named target
skill** plus **new data, arriving by any means**, and producing an honest, validated update.

## 1. Identify and load the target

The target might be named directly, found via a skill/memory listing, or handed over as an
uploaded `.skill` archive, a loose `SKILL.md`, or a folder. If it's a packaged `.skill` (a zip),
extract it first. **Read its current, complete content before changing anything** — every file,
not just the ones that seem relevant to the new data — because you can't safely judge whether new
information confirms, contradicts, or is redundant with what's already there without having read
all of it. Note anything the skill already does to date/tier its own claims (per
`evidence-and-proof.md`) — that's the format the update needs to keep matching.

## 2. Ingest the new data, whatever form it arrives in

The update might arrive as an uploaded archive, a video, a pasted claim, a URL, a live command's
output the user reports, or a direct instruction ("it's actually called X now"). The extraction
technique depends on the medium; the discipline afterward doesn't:

| Arrives as... | Extract with... |
|---|---|
| An archive/zip/rar, especially one containing session logs | `research-methods.md` §I (archive/session-log forensics) |
| A video | `research-methods.md` §J (frame extraction, contact sheets) |
| A named repo or package | `research-methods.md` §A/§B (search, then direct raw-fetch of actual source) |
| A pasted claim, a forwarded message, another AI's draft | Tier it like any other source — usually community/tutorial tier until corroborated, per `evidence-and-proof.md` §3 |
| A URL | Fetch it and tier the resulting page by what kind of source it actually is, not by the fact that it was linked |
| A live command's output the user reports (not one you ran yourself) | Treat as a secondhand claim at the tier of "the user's report," not as a probe result — re-run it yourself (`research-methods.md` §D/§F) if it's going to gate anything load-bearing |
| A probe you ran yourself, live, in this session | The highest tier available — this is direct E3/E4 evidence per `evidence-and-proof.md` §2 |

The "any means" case is exactly why the method catalogue is organized by *evidence medium* rather
than by *task* — ingesting an update is the same set of methods as initial research, aimed at a
narrower, already-scoped question.

## 3. Tier the new evidence and reconcile it against what's already there

For each new fact, decide which of these it is, and handle it accordingly:

- **Confirms an existing 🟡 fact** → promote it to 🟢, and update its date. This is the cheapest,
  most common, and most valuable kind of update — it's how a skill's confidence should organically
  increase over time as more evidence accumulates.
- **Contradicts an existing fact** → the higher tier wins (`evidence-and-proof.md` §3). Replace
  the stale claim, and **say so in the text**, not just in your own reasoning — "previously X;
  now confirmed Y as of <date>" is more useful to the next reader than silently swapping the
  number, because it shows the skill's own claims are actively maintained rather than static.
- **Is wholly new** → find the reference file it actually belongs to (by topic, per that skill's
  existing organization), or create one if it doesn't fit any existing file — don't wedge it into
  an unrelated section just because that file happens to be open.
- **Is lower-tier than what's already documented** → don't silently discard it either. Log that
  it was considered and why it didn't override the existing claim (a line in the target skill's
  own evidence notes, or in your own research ledger per `safety-and-persistence.md` §2) — this
  saves the next person who encounters the same lower-tier source from re-litigating it from
  scratch.

## 4. Apply the smallest edit that's honest about the change

Prefer a targeted edit — replace the specific stale line, section, or table row — over a
wholesale file rewrite. This preserves everything not actually touched, keeps the change
reviewable, and mirrors the same discipline used for any structured document: read the current
state, change only what the new evidence actually affects, leave the rest untouched, note what
you removed rather than letting it vanish silently.

Reserve a full rewrite for when the change is genuinely structural — moving to a different
complexity level (`skill-complexity-levels.md`), splitting one overgrown file into several, or a
reorganization the new evidence specifically motivates (e.g., discovering the target actually
spans two previously-conflated systems — this happened during this project's own construction,
see `case-studies.md`).

## 5. Keep the frontmatter description honest

If the update changes what the skill covers, how broad it is, or what should trigger it, update
`description` in the same pass. A stale description is worse than an imperfect one — it actively
misdirects whether the skill loads at all for a query that the body content would now actually
handle correctly.

## 6. Re-validate and re-package before calling it done

Run the same checks a fresh skill gets (`authoring-and-validating-skills.md` §3 — structure,
instruction quality, execution quality, and the drift test), then re-run the actual validation
and packaging tooling:

```sh
python3 /mnt/skills/examples/skill-creator/scripts/quick_validate.py /path/to/skill
```

An update that skips re-validation can silently break the very thing it was trying to fix — a
broken cross-reference to a renamed file, a frontmatter typo, a reference file that's now
orphaned because the section pointing to it was rewritten.

## 7. Report what changed, and why, tied to evidence

Not "I updated the skill" — which claims moved tier (and from what to what), which were replaced
(and by what evidence), which were newly added, what was considered and rejected, and what
specifically triggered the update. This is `safety-and-persistence.md`'s ledger discipline,
applied to a single update pass instead of a whole research project — and it's what makes the
*next* update to the same skill cheaper, because the trail of why each current claim is what it
is doesn't have to be reconstructed from scratch.
