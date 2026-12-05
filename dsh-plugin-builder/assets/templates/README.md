# Templates

Three starting points, one per shape from `SKILL.md` / `references/architecture.md`:

- `tool-plugin/` — a model-callable tool, no UI.
- `event-plugin/` — an observer/lifecycle plugin, no UI, no tool.
- `webui-panel-plugin/` — a dual-half plugin: host (owns credentials, exposes a
  loopback RPC route and, optionally, a tool) + client (a settings-card React
  component that talks to the host only through that RPC route). This is also
  the right starting point to adapt into an MCP-bridge-shaped plugin — see
  `references/architecture.md` §4 for the fully-worked real example
  (`@sugarforever/dsh-mcp-apps`) this pattern is drawn from.

**Every dependency version in these templates is a snapshot, not a pin to trust.**
See `references/distribution.md` §3 for why, and re-run
`npm view <package> dist-tags` for each `@deepseek-ai/dsh-*` dependency before
relying on these numbers — prefer `npx create-dsh-plugin` for a fresh scaffold,
which resolves current versions automatically.
