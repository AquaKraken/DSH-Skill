# Evidence and proof

## 1. The claim/proof vocabulary

Use these words precisely, and use them in the Skill's own output, not just in your working notes:

- **Claim** — something someone says is true. The starting point, never the ending point.
- **Documented fact** — stated by official/current documentation.
- **Source fact** — visible directly in current DSH source, types, or configuration.
- **Observed behavior** — reproduced on a real environment, once.
- **End-to-end proof** — a user-visible or system-visible behavior reproduced from input through
  the actual relevant DSH path (not just an API returning 200).
- **Independently corroborated fact** — supported by a second, unrelated source, or a second
  independent implementation, or a second probe run separately.
- **Unresolved** — evidence conflicts, is incomplete, or couldn't be reproduced this pass.

The discipline this enables: a claim can be *stated* immediately, but it should never be
*instructed* (written into a Skill as something the reader should just do) until it has climbed
to at least Source fact or Observed behavior for anything the reader will act on, and to
End-to-end proof for anything load-bearing or destructive.

## 2. Evidence strength, E0–E5

For each important claim, aim for the strongest evidence that's practical to obtain:

`E0 anecdote → E1 documentation → E2 current source/types → E3 targeted runtime probe → E4 end-to-end test → E5 independent cross-check`

- **E0** is a lead, not a basis for implementation — a forum post, a video, a half-remembered
  detail. Worth following up, never worth shipping on its own.
- **E1/E2** can establish a *contract* (what the API is supposed to do) but not that it actually
  behaves that way in the target environment.
- **E3/E4** prove behavior — something was actually run and its result actually observed.
- **E5** reduces the risk that E3/E4 was source-specific or environment-specific — the same
  behavior confirmed a second, independent way.

Not every claim needs E5. Calibrate to risk and churn: a cosmetic detail (a CSS variable name)
can stop at E2; a claim that will gate an install decision, a destructive action, or a security
boundary should reach at least E3/E4 before it's written as an instruction.

### Defining the research target before you start (do this first)

Write a one-paragraph research target and turn it into atomic, falsifiable questions before
browsing anything:

```text
Skill name and intended trigger:
User problem it solves:
DSH surface(s) involved: Host / Client / Shared / Tool / Event-Hook / Service / MCP / Skill / Preset / package-bundle / CLI
Target DSH version/profile, if known:
What must be current/verified vs. may stay conceptual:
What counts as proof for this Skill:
Explicitly out of scope:

Q1: What is the current API for registering the capability?
Q2: Which package owns that API?
Q3: Which services must be injected?
Q4: What happens on unload?
Q5: How is it packaged for installation?
Q6: Does it actually work in a running profile?
Q7: What failure mode appears when its dependency is removed?
Q8: Which parts are version-sensitive?
```

Researching a vague topic ("learn DSH plugins") and filling a Skill with whatever search returns
is the single most common way this discipline gets skipped without anyone noticing.

## 3. Source authority hierarchy

When sources disagree, trust the higher tier unless a newer source at the *same or higher* tier
explicitly supersedes it:

1. The exact target DSH installation/source/commit, inspected directly.
2. Current official DSH source, generated types, package metadata, and tests.
3. Current official DSH docs/tutorials for the same version family.
4. Current official examples, cookbooks, or in-repo reference plugins.
5. A maintained third-party plugin implementing the same seam — especially one that's tested and
   CI-published.
6. Community plugin directories, issue discussions, engineering writeups.
7. Community tutorials and blog posts.
8. Videos, screenshots, social posts.
9. Unattributed search snippets or summaries.

A DSH agent's own `session.v3.jsonl` transcript (see `research-methods.md` §I) sits between tiers
1 and 2 in strength — it's a *record* of a real live system's actual behavior, so treat it as
close to tier 1, but remember it's a snapshot from the past: a fresh tier-1 check still wins if
the two disagree.

Lower tiers are discovery signals, never an override of stronger current evidence.

### The date rule

Every unstable fact needs a research date or a clear version anchor, written into the Skill
itself:

- `verified against dsh v0.1.7-rc.2`
- `observed in profile X on 2026-09-27`
- `community report, dated 2026-08-17; not independently reproduced`

Never describe developer-preview behavior as a permanent specification. A version number with no
date attached is unfalsifiable the moment it's read six months later.

## 4. The 🟢/🟡 shorthand for Skill text

For quick in-line tagging inside a Skill's prose (as opposed to a full ledger — see
`safety-and-persistence.md` §2), a two-level shorthand is enough:

- 🟢 — confirmed this pass at tier 1–4 / evidence strength E2 or above.
- 🟡 — consistent across sources but only tier 5–9 / E0–E1, or not independently re-confirmed
  this pass. Reads as "verify again before relying on this."

Don't let a tag creep upward through later editing — rewriting the prose around a fact is not the
same as re-checking it. If it was 🟡 when written and wasn't re-verified, it stays 🟡.

## 5. Resolving contradictions — worked examples

**A single source straddling two tiers.** A tutorial video's introductory slide showed simplified
pseudocode (`ctx.tools.add(...)`); the same video's own case-study segment, minutes later, showed
a real GitHub repository's actual source (`ctx.tools.register(...)`). These directly conflict.
Resolution: the slide is tier 8 (video) at E0; the on-screen real repository is tier 5 at E2,
independently confirmed by a direct raw-fetch of that same repo's source (also tier 5/E2) and by
a separately-sourced community tutorial book (tier 7) agreeing with `.register`. The higher tier
wins, and — because a single source produced both — the resolution itself was written into the
final Skill as an explicit illustration of this exact principle, rather than silently discarding
the wrong one.

**A live registry query overturning an assumption.** A tempting shortcut after finding one stale
`latest` npm dist-tag was to conclude "always prefer the `next` tag." Running the same E3 probe
(a live registry query) across every related package instead of just one surfaced a genuine
exception where `latest` was *ahead* of `next` for a different package in the same family. The
correct, generalized rule ended up being "check dist-tags per package," not a blanket
substitution — found only because the probe was repeated rather than trusted after one success.

**Tiering a whole prior draft, not just one fact.** A full draft Skill (from another AI, or an
earlier version of your own work) is a bundle of claims at inconsistent tiers, not one claim.
Split it on two independent axes: its *process/structure* (a testing checklist, a validation
method, a research discipline) can be genuinely strong regardless of whether its *facts* are
verified — process quality and factual accuracy don't move together. Its *concrete facts*
(version numbers, specific API shapes, specific commands) are tier 6–7 until independently
re-checked, no matter how confidently they're stated. Keep the former, re-derive the latter from
a live probe — and when the live probe disagrees with the draft, that disagreement is itself a
finding worth recording, not an error to quietly paper over.
