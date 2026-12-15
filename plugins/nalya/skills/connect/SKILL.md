---
name: connect
description: Connect the developer's tools to Nalya from the terminal. Shows Nalya's Marketplace for this app (what is connected, what can be, and what the codebase already uses), and walks through one tool's setup exactly as its console form does. A tool that takes a key or a sign-in is finished in its console form, which this skill links to, so no key passes through the chat. Use when the developer asks to connect a tool to Nalya, or asks which tools Nalya can connect.
---

# Connect tools to Nalya

Nalya reads from, and with approval acts in, the tools an app already uses.
Each one is a connection in Nalya's Marketplace. This skill makes those
connections from the terminal, through the Nalya MCP server's
`list_connectors`, `connector_setup` and `connect_tool` tools.

If those tools aren't available, the Nalya server isn't signed in: ask the
developer to sign it in from Claude Code's list of MCP servers and click
**Allow** on the Nalya page that opens (with **Read and act when you ask**:
connecting is an action), then ask again. If a tool says the Marketplace isn't
enabled on the account, say so and stop.

## Rules

- **No secret in the chat, ever.** Not a vendor key, token, service account
  or Nalya key. Keys are typed by the developer into Nalya's own form in the
  console, which checks them read-only and stores them sealed. If the
  developer pastes one anyway, don't use it: tell them to revoke it at the
  vendor and make a new one in the form.
- Never store a key anywhere yourself, in the repository or on GitHub.
- Follow the steps `connector_setup` returns, in order, word for word in
  meaning. They are the same steps as the console form: one path, no forks.
  Their marks: `**Label**` is something to click, `` `value` `` text to type
  or paste, a link a page to open.
- Change nothing in the repository without saying what and why first, and
  leave it uncommitted unless a step says to commit. Anything that is merged
  on GitHub is merged there by the developer, never by you.

## 1. Find the app

`list_apps`, then match this repository: the bundle ID or application ID in
the iOS project or Android build file. A dual-store app is two apps in Nalya;
connect each one the developer wants. If nothing matches, ask which app, once.

## 2. Show what can connect

Skip this when the developer already named a tool: go to step 3.

`list_connectors` for the app. Also look through the repository's dependency
and build files for the tools the list names (the setup skill's
reference/signatures.md says what each one looks like in code), so the list
leads with what the code already uses.

Show a short list, grouped:

1. **Connected**: names only.
2. **In this codebase, not connected yet**: each with its `about` line.
3. **Others worth connecting** for what the app does (at most five), each with
   its `about` line.

Say for each whether it connects here (`connect: connect_tool`) or in its
console form (`connect: console`, a key or a sign-in). Leave out
`connect: request` tools unless asked; for those, give the `link`, where the
developer can ask Nalya for it. Then ask which to connect.

## 3. Connect one tool

`connector_setup` for the tool.

- **`connect: console`** (a key or a sign-in): give the steps short, then give
  the developer the form's `link` to open. Say they finish there: the form
  checks the key read-only and stores it sealed. When they say it's done, call
  `list_connectors` and confirm the tool shows `state: connected`.
- **`connect: connect_tool`**: follow `terminal_steps` when there are any,
  else `website_steps`. Check each step you can from here before moving on,
  and leave anything done on GitHub or in another product to the developer.
  Then call `connect_tool` with the form's non-secret `fields` the steps name
  (often none). Its error says what's missing; fix that and call again.

If a step fails, say what failed and what to do, and stop there rather than
skipping ahead.
