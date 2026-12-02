# Nalya in other coding agents

The Nalya MCP server works in any agent that supports remote MCP servers over
streamable HTTP. The skills in `plugins/nalya/skills/` use the open Agent Skills format
(`SKILL.md` folders), which Cursor, Codex, VS Code Copilot and Gemini CLI also
read. `/nalya:setup` as a slash command is Claude Code
only; in other agents the same skills load when the ask fits, or by name.

Get the skills by cloning this repository
(`git clone https://github.com/nalya-io/nalya-plugin`); they are the
folders under `plugins/nalya/skills/`.

Most agents (Cursor, Codex, VS Code Copilot, Gemini CLI) can sign in with the
browser instead: add the server with no key, and when the agent says it needs
sign-in, open it and click **Allow** on Nalya's page. Use a key only where an
agent can't sign in.

Every option below reads your key from an environment variable or a prompt,
so it never sits in a file you commit. Get the key from Nalya → Settings →
MCP keys, and set it in your shell profile:

```
export NALYA_MCP_KEY=vq_your_key
```

The skills you'll want are `store-reviews`, `aso`, `crash-triage`,
`flags-experiments`, `releases`, `revenue` and `setup`.

## Cursor

MCP server, in `.cursor/mcp.json` (project) or `~/.cursor/mcp.json` (all
projects):

```json
{
  "mcpServers": {
    "nalya": {
      "url": "https://api.nalya.io/api/mcp",
      "headers": { "Authorization": "Bearer ${env:NALYA_MCP_KEY}" }
    }
  }
}
```

Skills: copy the skill folders into `.agents/skills/` or `.cursor/skills/` in
your project, or `~/.cursor/skills/` for all projects.

## OpenAI Codex CLI

MCP server, in `~/.codex/config.toml` (or `.codex/config.toml` in a trusted
project):

```toml
[mcp_servers.nalya]
url = "https://api.nalya.io/api/mcp"
bearer_token_env_var = "NALYA_MCP_KEY"
```

Skills: copy the skill folders into `.agents/skills/` in your repository, or
`~/.agents/skills/` for all projects.

## VS Code with GitHub Copilot

MCP server, in `.vscode/mcp.json`. VS Code asks for the key the first time
and stores it, so it isn't in the file:

```json
{
  "inputs": [
    {
      "type": "promptString",
      "id": "nalya-key",
      "description": "Nalya MCP key (Nalya → Settings → MCP keys)",
      "password": true
    }
  ],
  "servers": {
    "nalya": {
      "type": "http",
      "url": "https://api.nalya.io/api/mcp",
      "headers": { "Authorization": "Bearer ${input:nalya-key}" }
    }
  }
}
```

Skills: copy the skill folders into `.github/skills/` in your repository, or
`~/.copilot/skills/` for all projects.

## Gemini CLI

This repository is also a Gemini CLI extension (`gemini-extension.json`):
it registers the Nalya MCP server, and Gemini asks for your key and keeps it
in your system keychain. It doesn't load the skills; copy those as below.
Install it with:

```
gemini extensions install https://github.com/nalya-io/nalya-plugin
```

Or add only the MCP server, in `~/.gemini/settings.json` or
`.gemini/settings.json`:

```json
{
  "mcpServers": {
    "nalya": {
      "httpUrl": "https://api.nalya.io/api/mcp",
      "headers": { "Authorization": "Bearer ${NALYA_MCP_KEY}" }
    }
  }
}
```

Skills: copy the skill folders into `.agents/skills/`
or `.gemini/skills/` in your project, or `~/.gemini/skills/` for all
projects.

## Windsurf

MCP server, in Windsurf's `mcp_config.json`:

```json
{
  "mcpServers": {
    "nalya": {
      "serverUrl": "https://api.nalya.io/api/mcp",
      "headers": { "Authorization": "Bearer ${env:NALYA_MCP_KEY}" }
    }
  }
}
```

## Any other MCP client

Server URL `https://api.nalya.io/api/mcp`, transport streamable HTTP, header
`Authorization: Bearer <your Nalya MCP key>`. Keep the key in the client's
secret store or an environment variable, never in a committed file.
