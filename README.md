# Nalya plugin

[Nalya](https://nalya.io) is a growth platform for mobile apps on the App Store
and Google Play. This repository holds Nalya's plugin for Claude Code, and the
setup for using Nalya in other coding agents. With it, your coding agent can
answer store reviews, work on your store listing, triage crashes, run feature
flags and experiments, ship releases and read in-app purchase revenue through
your Nalya account.

## Install in Claude Code

```
/plugin marketplace add nalya-io/nalya-plugin
/plugin install nalya@nalya
```

Or from a terminal: `claude plugin marketplace add nalya-io/nalya-plugin` then
`claude plugin install nalya@nalya`.

What the plugin does, and what it runs and sends, is in
[`plugins/nalya/README.md`](plugins/nalya/README.md).

## Other coding agents

Cursor, OpenAI Codex, VS Code with GitHub Copilot, Gemini CLI and Windsurf:
see [`OTHER-AGENTS.md`](OTHER-AGENTS.md).

## What's here

- `plugins/nalya/`: the Claude Code plugin (skills, the Nalya MCP server
  entry, icon, license).
- `.claude-plugin/marketplace.json`: the marketplace that lists it.
- `OTHER-AGENTS.md` and `gemini-extension.json`: setup for other agents.

Check the plugin with `claude plugin validate plugins/nalya`.

## License

MIT. See `LICENSE`.

Privacy policy: https://nalya.io/privacy. Support: support@nalya.io.
