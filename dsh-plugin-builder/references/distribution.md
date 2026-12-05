# Distribution: bundles, profiles, versions, publishing (updated 2026-12-05)

## 1. Bundle vs. profile

- **Bundle (`🟢`):** an npm package carrying `"dsh": { "bundle": { "patch": "./cordis.patch.yml" } }` in `package.json`. Reusable and versioned.
- **Profile (`🟢`):** a runnable composition at `~/.dsh/profiles/<name>/` (or `$DSH_HOME/profiles/<name>/`). Its own `cordis.patch.yml` holds local overrides.

**Layer resolution order** (later replaces earlier by row `id` — **replace, not deep-merge**):
bundle `cordis.patch.yml`s → profile `cordis.patch.yml` → home-level patch → CLI `--patch <path>` (`dsh web --patch "$PWD/my-plugin.cordis.yml"` `🟢`).

```yaml
- insert:
    - id: my-plugin-instance          # stable id for overrides/removal
      name: '@scope/my-plugin'        # npm package name, never "./dist/index.js"
      config:
        serverName: example
        timeoutMs: 30000
```

## 2. Representative `package.json` (`🟢`)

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
  "engines": { "node": ">=24.9.0" },
  "peerDependencies": {
    "@deepseek-ai/cordis": "^4.1.0",
    "@deepseek-ai/dsh-tools": "^0.2.2-rc.1"
  }
}
```

Notes (`🟢`):
- Put `@deepseek-ai/cordis` and all `@deepseek-ai/dsh-*` imports in `peerDependencies` (host provides the runtime instance).
- **Node.js engine:** DSH 0.2.2-rc.x docs note Node.js `>=24.9` (earlier 0.1.x plugins used `^22.19.0 || >=24.0.0`); verify against the target DSH release's `package.json`.
- DSH's plugin manager shells out to `pnpm`. Ship `.d.ts` declarations under `lib/types/`.

## 3. Dated version calibration snapshot — 2026-12-05

**Calibration point only — never copy blindly.** Always re-query `npm view <pkg> dist-tags` before pinning. Previously calibrated `2026-09-26` (`@deepseek-ai/dsh@0.1.5-rc.3` / `next: 0.1.7-rc.2`, `cordis@4.0.4`); updated `2026-12-05` from npm & `deepseek-ai/deepseek-harness`:

| Package | Observed `2026-12-05` | Notes |
|---|---|---|
| `@deepseek-ai/dsh` | npm `latest`: `0.2.2-rc.5` (Nov 18, 2026); repo `master`: `0.2.3-alpha.3` | `dsh` family shares one version bump; `alpha`/`canary` map to matching dist-tags, `rc` maps to `next` (or `latest` on preview releases) |
| `@deepseek-ai/cordis` | npm `latest`: `4.1.0` (Nov 2026); repo `master`: `4.2.0-alpha.2` | Vendored framework releases on its own sequence independent of `dsh` |
| `@deepseek-ai/dsh-*` subpackages | Follow `dsh` sequence (`0.2.2-rc.5` / `0.2.3-alpha.3`) | Check `dist-tags` per package — `latest` and `next` can diverge |
| `create-dsh-plugin` | Community scaffolder (`whyihaveyou/dsh-suite`) | Auto-resolves current tags at scaffold time |

```sh
npm view @deepseek-ai/dsh dist-tags
npm view @deepseek-ai/cordis dist-tags
npm view @deepseek-ai/dsh-tools dist-tags
```

## 4. Confirmed install / run commands (`🟢`)

```sh
# Launch Web UI (http://127.0.0.1:3080; pass --no-open over SSH/headless)
npx @deepseek-ai/dsh web

# Install published bundle, GitHub repo, local checkout, or tarball
npx @deepseek-ai/dsh plugin --profile web add @scope/my-plugin
npx @deepseek-ai/dsh plugin --profile web add github:owner/repo
npx @deepseek-ai/dsh plugin --profile web add /absolute/path/to/my-plugin
npx @deepseek-ai/dsh plugin --profile web add ./my-plugin-0.1.0.tgz

# Remove bundle (and its patch contributions)
npx @deepseek-ai/dsh plugin --profile web remove @scope/my-plugin

# Inspect assembled config without booting
npx @deepseek-ai/dsh --profile web --dump-config | grep my-plugin
```

In **Creator mode** (DSH 0.2.x Web UI), `plugin_manager` can install/configure bundles from chat; with HMR enabled, check for `application: applied` (otherwise `restart-required` means restart DSH).

## 5. Install & build gotchas

- **Native build scripts withheld (npm/pnpm ≥10):** Approve `koffi`, `node-pty`, etc. via `pnpm approve-builds`.
- **Use `pnpm` consistently** inside profile directories; mixing `npm` and `pnpm` surfaces unrelated peer conflicts.
- **Hoisted pnpm copies, not symlinks:** `$DSH_HOME/profiles/<name>/node_modules/<plugin>/` is a directory copy — re-sync or reinstall after editing source before testing live.
- **Never hand-edit `cordis.yml`** (generated); edit `cordis.patch.yml`.
- **Restart DSH** after changing bundle composition unless HMR explicitly reports `application: applied`.

## 6. Publishing & community catalogs

1. **Tokenless npm Trusted Publishing (OIDC) is now mandatory best practice:** npm began restricting 2FA-bypassing tokens in Aug 2026 and enforces direct-publishing restrictions in Jan 2027. Claim the package name once (`npm publish --access public`), then configure **Settings → Trusted Publisher → GitHub Actions** on npmjs.com so releases publish via OIDC with zero long-lived `NPM_TOKEN`.
2. **Tag-locked releases:** Bump with `npm version patch`, push tag `vX.Y.Z`, and publish a matching GitHub Release. CI runs typecheck + tests + build, verifies tag === `package.json` version, publishes to npm, and attaches the `.tgz` asset.
3. **Discoverability & catalogs (updated 2026-12-05):**
   - Add the `dsh-plugin` GitHub topic to your repository (official README recommendation `🟢`).
   - Community directories: `whyihaveyou/dsh-suite` (daily compat-CI checking peer ranges, clean disposable-profile install, and `--dump-config`), `dshworks/awesome-dsh-plugins`, and `awesome-dsh-plugin/awesome-dsh-plugin`.
   - Dry-run all three compat checks locally before submitting.

## 7. Future-proofing checklist

- Document exact verified `@deepseek-ai/dsh-*` & `@deepseek-ai/cordis` versions **with the date**.
- Use `ctx.get('optionalService')` for non-essential services so upstream renames degrade gracefully.
- Re-run `--dump-config` and your disposable-profile smoke test after every DSH bump.
