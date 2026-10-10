# Distribution: bundles, profiles, versions, publishing

## 1. Bundle vs. profile — the two composition concepts

- A **bundle** is an npm package that carries a config layer. It declares
  `"dsh": { "bundle": { "patch": "./cordis.patch.yml" } }` in `package.json`. Publishing a bundle
  is how you make a plugin's composition reusable and versioned. 🟢
- A **profile** is the actual runnable composition, living at `~/.dsh/profiles/<name>/` (or
  `$DSH_HOME/profiles/<name>/` when `DSH_HOME` is set) 🟢 — confirmed from a real plugin's
  README. Its own `cordis.patch.yml` is the hand-editable local-override layer.

Layer resolution order (later overrides earlier, and — per `design-principles.md` #12 — an
override *replaces* a row by id, it does not deep-merge): each bundle's `cordis.patch.yml` in
profile-bundle order → the profile's own `cordis.patch.yml` → a home-level patch → any
`--patch <path>` CLI overlay, in the order given. The CLI overlay flag is 🟢-confirmed real:
`dsh web --patch "$PWD/my-plugin.cordis.yml"`.

`cordis.patch.yml` mounts your plugin(s) by **package name** (never a relative path once
published) and can carry a `config` block matching your exported `Config` schema — 🟢, this
exact shape ships in a real, currently-published plugin's own bundle patch:

```yaml
- insert:
    - id: my-plugin-instance          # a stable id — used for later overrides/removal
      name: '@scope/my-plugin'        # the npm package name, not "./dist/index.js"
      config:
        serverName: example
        timeoutMs: 30000
```

## 2. A representative `package.json`, current as of a real published plugin (v0.1.2, MIT)

```json
{
  "name": "@scope/my-dsh-plugin",
  "version": "0.1.0",
  "type": "module",
  "main": "lib/index.js",
  "types": "lib/types/index.d.ts",
  "exports": {
    ".": { "types": "./lib/types/index.d.ts", "default": "./lib/index.js" },
    "./client": { "types": "./lib/types/client/index.d.ts", "default": "./lib/client.js" },
    "./package.json": "./package.json"
  },
  "dsh": {
    "bundle": { "patch": "./cordis.patch.yml" },
    "client": { "platform": "web", "inject": ["@deepseek-ai/dsh-client-connection"] }
  },
  "files": ["lib/index.js", "lib/client.js", "lib/types/**/*.d.ts", "cordis.patch.yml", "README.md", "LICENSE"],
  "scripts": { "build": "tsdown && tsc -p tsconfig.types.json", "typecheck": "tsc --noEmit", "test": "vitest run" },
  "peerDependencies": {
    "@deepseek-ai/cordis": "^4.0.1",
    "@deepseek-ai/dsh-tools": "^0.1.0-rc.6"
  },
  "devDependencies": {
    "@deepseek-ai/cordis": "^4.0.1",
    "@deepseek-ai/dsh-tools": "^0.1.0-rc.6",
    "typescript": "^5.9.3",
    "tsdown": "^0.15.0",
    "vitest": "^3.2.4"
  }
}
```

Notes that matter, 🟢 unless marked otherwise:

- `@deepseek-ai/cordis` and every `@deepseek-ai/dsh-*` package your host/client code imports
  types from belong in `peerDependencies` (the host process supplies the real runtime instance).
- Node engine requirement, confirmed from a real plugin's own README: `^22.19.0 || >=24.0.0`.
- DSH's plugin manager shells out to `pnpm` — the real README's example pins
  `npm install --global pnpm@11.7.0`; treat the exact version as illustrative, not a hard rule,
  and check what the target DSH release actually expects.
- A `types` build step producing `lib/types/**/*.d.ts` alongside the bundled `.js` output is the
  observed real convention, not optional polish.

## 3. Live-verified package version snapshot — 2026-09-26

**This is a dated calibration point, not a pin to copy blindly.** It was produced by directly
querying `registry.npmjs.org`'s dist-tags for each package, right before writing this file.
Re-run the equivalent check before trusting any version number here, including this one —
the whole reason this table exists is to demonstrate *how* to calibrate, not to freeze the
answer:

| Package | `latest` | `next` / `alpha` | Observation |
|---|---|---|---|
| `@deepseek-ai/dsh` | `0.1.5-rc.3` | `next: 0.1.7-rc.2`, `alpha: 0.1.7-alpha.2` | `latest` lags `next` |
| `@deepseek-ai/cordis` | `4.0.4` | `next: 4.0.1-rc.4` | **inverted** — here `latest` is *ahead* of `next` |
| `@deepseek-ai/dsh-tools` | `0.0.1-rc.1` (stale, Aug 2026) | `next: 0.1.7-rc.2` | huge gap — the classic trap |
| `@deepseek-ai/dsh-session` | `0.0.1-rc.1` | `next: 0.1.7-rc.2` | same pattern |
| `@deepseek-ai/dsh-client-runtime` | `0.0.1-rc.1` | `next: 0.1.1-rc.2` | same pattern |
| `@deepseek-ai/dsh-client-ui-slots` | `0.0.1-rc.1` | `next: 0.1.7-rc.2` | same pattern |
| `@deepseek-ai/dsh-base` / `dsh-web-app` | `0.0.1-rc.1` | `next: 0.1.7-rc.2` | same pattern |
| `create-dsh-plugin` | `0.2.3` | (single tag) | scaffolder itself, no split |

And — the single best piece of evidence for "don't copy an existing plugin's version pins
blindly" in this entire skill — a **real, currently-published, tested, CI'd plugin**
(`@sugarforever/dsh-mcp-apps`, published as v0.1.2) ships with every `@deepseek-ai/dsh-*` peer
dependency pinned to `^0.1.0-rc.6` — an *older* line than the registry's current `next` tag
(`0.1.7-rc.2`) at the moment this snapshot was taken. The plugin is real, works, and was recently
published — it's simply not chasing the newest pre-release, which is a perfectly legitimate
choice, but not one to copy without checking whether *your* plugin needs the newer line's APIs.

**The general, durable rule** (not the specific numbers above, which will already be stale by the
time you read this): query the registry's dist-tags for every `@deepseek-ai/dsh-*` package you
depend on, don't assume `latest` is actually the current line, and record the exact versions you
verified against alongside the date — exactly as this table does.

```sh
npm view @deepseek-ai/dsh-tools dist-tags   # repeat per package; or:
npm view @deepseek-ai/dsh-tools versions --json | tail -20
```

`npx create-dsh-plugin` resolves and pins working versions automatically at scaffold time, which
is the best reason to use it for a fresh plugin instead of hand-writing `package.json`.

## 4. Confirmed real install / run commands

Straight from a real, currently-published plugin's own README:

```sh
# Run the Web profile without installing DSH globally
npx @deepseek-ai/dsh web
# → serves the Web UI at http://127.0.0.1:3080 by default, initializing
#   ~/.dsh/profiles/web (or $DSH_HOME/profiles/web) on first run

# Install a published bundle into that profile
npx @deepseek-ai/dsh plugin --profile web add @scope/my-plugin

# Install a local checkout during development
npx @deepseek-ai/dsh plugin --profile web add /absolute/path/to/my-plugin

# Install a tarball (e.g. downloaded from a GitHub Release)
npx @deepseek-ai/dsh plugin --profile web add ./my-plugin-0.1.0.tgz

# Remove it again (also removes the bundle's own patch contributions)
npx @deepseek-ai/dsh plugin --profile web remove @scope/my-plugin

# Verify composition without booting anything
npx @deepseek-ai/dsh --profile web --dump-config | grep my-plugin
```

## 5. Debugging install/build friction

- **npm/pnpm ≥10 withhold native install scripts** (packages like `koffi`, `node-pty`) as a
  supply-chain hardening default. If an install stalls with no obvious error, approve the
  scripts explicitly: `npm approve-builds` / `pnpm approve-builds`. This is expected friction.
- **Install into a profile with the same package manager DSH's plugin manager itself uses**
  (pnpm) — mixing package managers inside one profile directory can surface unrelated
  pre-existing peer conflicts that have nothing to do with your plugin.
- **A hoisted pnpm linker means the installed plugin is a real directory copy, not a symlink
  back to your source.** Editing your source tree does not automatically update what DSH is
  actually running — re-sync or reinstall before testing against a live instance. See
  `case-study-lessons.md` for how this actually bit a real build.
- **`cordis.yml` (no "patch") is generated — never hand-edit it.** `cordis.patch.yml` is the
  layer you're meant to edit.
- **Config/profile changes are not hot in the way plugin code sometimes is.** Restart the DSH
  process after changing which bundles a profile includes.

## 6. Publishing — the modern, CI-driven path

A real, currently-published plugin's release workflow (🟢, worth copying near-verbatim):

1. `npm publish --access public` locally, once, to claim the package name.
2. On npmjs.com, under the package's **Settings → Trusted Publisher**, configure **GitHub
   Actions** with the exact org/user, repository, and workflow filename. This lets CI publish via
   GitHub OIDC with **no long-lived `NPM_TOKEN` secret** — a meaningfully better security posture
   than a classic publish token in CI, and simple enough that there's little reason not to do it
   for any plugin you intend to maintain past a first release.
3. Ongoing releases: bump the version (`npm version patch`), push the tag, and publish a matching
   GitHub Release (tag `v0.1.1` for package version `0.1.1` — a mismatched tag fails before
   publication). The Release event triggers the workflow, which runs the full test/typecheck/
   build gate, publishes to npm, and attaches the built tarball as a Release asset. Reruns for an
   already-published version safely skip the (immutable) npm step and still complete the rest.
4. Submit to the community catalog (`whyihaveyou/dsh-suite`) with: the exact npm package name,
   the GitHub repo, a one-line description, a category, why it belongs relative to similar
   existing plugins, and the minimum DSH version you verified it against.
5. The catalog runs a daily compatibility check on every listed plugin: a static comparison of
   declared `peerDependencies`/`engines` against current registry versions, an actual
   `dsh plugin --profile <tmp> add <pkg>` into a throwaway profile, and confirmation the
   plugin's row appears in `--dump-config` for that throwaway profile. Dry-run all three
   yourself before submitting.

## 7. "Future-proofing" a plugin, concretely

- Record the exact `@deepseek-ai/dsh-*` versions you verified against **and the date**, the way
  §3's table does — a version number with no date attached is unfalsifiable six months later.
- Prefer `ctx.get('name')` (soft, returns `undefined`) over a hard `inject` for any service
  that's genuinely optional to your plugin's core function, so an upstream rename/removal
  degrades your plugin instead of breaking it outright.
- Keep the host half's public surface (RPC endpoints, config schema) documented in your own
  `README.md`/`CHANGELOG.md` — when DSH's plugin-facing APIs shift, your own contract with your
  browser half is what you control and can keep stable independently.
- Re-run the verify loop from `SKILL.md` Step 2 after any DSH upgrade, before assuming your
  plugin still works.
