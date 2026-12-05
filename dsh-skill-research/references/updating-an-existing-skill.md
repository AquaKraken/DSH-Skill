# Updating an existing skill with new data (updated 2026-12-05)

A DSH skill is never "permanently done." Use this workflow to ingest new evidence and produce an honest, minimal, validated update.

## 1. Identify and load the full target
Locate the target skill (folder, `.skill`/`.zip`/`.rar`, or loose `SKILL.md`). Extract archives completely and **read every file** before editing so you know what already exists, how claims are tiered (`🟢`/`🟡`), and which cross-references exist.

## 2. Ingest new data by medium

| Medium | Method (`research-methods.md`) |
|---|---|
| `.zip` / `.rar` / session logs | §I archive forensics (with `libarchive` fallback for RAR5 if `unrar` is missing) |
| Video | §J uniform frame sampling + contact sheets + full-res code crops |
| Named repo / package | §A/§B search + direct raw source & `npm view <pkg> dist-tags` |
| Pasted claim / another AI's draft | Tier as community/secondary until corroborated (`evidence-and-proof.md` §3) |
| Live CLI / Creator mode probe | §D/§F highest tier (E3/E4 direct observation) |

## 3. Reconcile by evidence tier
- **Confirms a `🟡` claim:** promote to `🟢` and update the date.
- **Contradicts an existing claim:** higher tier wins. Replace the stale claim and note the transition ("previously X; now confirmed Y as of YYYY-MM-DD").
- **Wholly new fact:** place in the matching topical reference file (or create one if needed); never cram it into an unrelated section.
- **Lower-tier than existing evidence:** do not overwrite; record briefly why it was considered and rejected.

## 4. Apply the smallest honest edit
Prefer targeted edits over full rewrites unless structural changes are justified (e.g., splitting an oversized `SKILL.md` to fit DSH's **8,192-char compaction-pruner budget**, or flattening a double-nested folder).

## 5. Keep frontmatter & metadata current
Update `description` if scope or triggers changed, and bump `metadata.version` / `metadata.updated` / `metadata.dsh-baseline` so downstream readers see when the skill was last calibrated.

## 6. Re-validate before finishing
Check all four gates from `authoring-and-validating-skills.md` §3:
- Frontmatter parses, `name` matches folder name, no double-nested `<name>/<name>/SKILL.md`.
- **Every `.md` file is ≤ 8,192 chars** (compaction-pruner safe).
- Every relative reference link resolves; zero orphan files.
- Drift test passes.

## 7. Report what changed and why
State concretely: which claims moved tier, which stale facts were replaced (with source + date), what was added, what structural fixes were made, and what remains unresolved.
