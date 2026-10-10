# Safety, trust, and research persistence

## 1. Treat third-party DSH plugins/bundles as executable host code

A plugin recommendation is a code-execution recommendation. Before recommending installation of
anything not authored in this research session, inspect:

- package scripts (anything that runs at install time),
- the full dependency tree, not just direct dependencies,
- any patch/bundle files it ships (`cordis.patch.yml` and similar — these mount things too),
- what filesystem/network/process access it plausibly needs versus what it actually requests,
- credential handling, if any,
- the source repository and the exact commit/version being considered,
- whether it runs code at boot versus only on explicit invocation.

Use a disposable profile for anything unfamiliar (`research-methods.md` §F) rather than the
user's primary one. **Never present "community-listed" as "officially endorsed"** — a catalog
listing is a discoverability signal, not a trust signal. Don't infer safety from star count or
directory placement; those measure popularity, not safety.

This is the research-and-recommendation-time counterpart to `dsh-plugin-builder`'s own
security-review checklist (which governs *building* a plugin) — this file governs *vetting one
someone else built* before telling a user to install it.

## 2. Persisting research state across an interruption

Long DSH research routinely crosses many turns and tool calls. Persist a durable research-state
record — not just in your own working memory — containing:

- the research question(s), atomic and falsifiable,
- sources inspected, each with its tier and date (`evidence-and-proof.md` §3–4),
- the current target DSH version/commit,
- a claim/evidence ledger: one row per atomic question, with its current strength (E0–E5) and
  status (Claim / Documented fact / Source fact / Observed behavior / End-to-end proof /
  Independently corroborated / Unresolved),
- probes already executed and their raw results,
- tests already passed or failed,
- open contradictions, explicitly, rather than silently favoring whichever result came last,
- the exact next action,
- anything that must **not** be repeated (a destructive step, a slow build, an install that
  already succeeded).

A minimal ledger row:

```text
Q: Does ctx.tools.register() auto-attach its disposer, or does it need explicit ctx.effect()?
Evidence: real source (sugarforever/dsh-mcp-apps, src/index.ts) explicitly wraps the call in
          ctx.effect(() => ctx.tools.register(...), 'label') — E2/Source fact, tier 5, 2026-09-26
Status: Observed behavior (pattern followed, not independently unit-tested this pass)
Next: none — sufficient for a 🟢 tag in the produced Skill
```

## 3. Recovering after an interruption

After any interruption — a dropped tool call, a truncated turn, a restarted session — resume with
`persist → probe → inspect → reconcile → continue`, not with "run the last step again":

1. **Persist** whatever state exists right now, even if incomplete, before doing anything else.
2. **Probe** the actual current state (disk, process, profile, logs, test output) rather than
   assuming the last action's outcome.
3. **Inspect** what that probe actually shows, against the ledger's expectation.
4. **Reconcile** any mismatch — did the interrupted step actually complete? Partially? Not at all?
5. **Continue** from the first genuinely-unproven step, not from wherever feels safest to restart.

Do not repeat a destructive or time-consuming step merely because the previous turn was
interrupted — an install, a build, or a profile mutation may well have already completed, and
re-running it blind risks a duplicate side effect or a corrupted partial state on top of a
successful one. Inspecting first is almost always cheaper than re-running blind.
