---
name: crash-triage
description: Find and fix a mobile app's top crashes, ANRs and errors with Nalya. Lists issues ranked by user impact from Google Play vitals, PostHog error tracking and Nalya SDK crash reports, shows stack traces and a first triage, then traces the crash into this repository to fix it, and marks the issue resolved or muted. Use when the developer asks about crashes, ANRs, crash reports, stack traces from production, what is crashing, crash-free users, or wants to triage or fix a production crash in an Android or iOS app.
---

# Crash triage with Nalya

This skill works through the tools of the Nalya MCP server
(`https://api.nalya.io/api/mcp`; in Claude Code they're named
`mcp__plugin_nalya_nalya__*`). It needs a Nalya account with the app connected.
If those tools aren't available, the server isn't signed in: in Claude Code,
tell the developer to run `/mcp`, pick **nalya** and choose **Authenticate**
(Nalya opens in the browser; they click **Allow**); in another agent, point them to `OTHER-AGENTS.md` in
https://github.com/nalya-io/nalya-plugin. Never ask for a key in the chat.

## Steps

1. Find the app with `list_apps` (match the package name or bundle ID in the
   repository, or ask).
2. Run `sync_issues` if the developer wants the latest data. It's safe.
3. `list_issues` gives open issues ranked by impact. Lead with the top one or
   two, with their user and event counts.
4. `get_issue` gives the full issue: Nalya's triage and, for SDK-reported
   crashes, recent stack traces.
5. Trace the stack frames to files in this repository, read the code, and
   explain the likely cause. Say where you're inferring and where the trace
   shows it.
6. Propose the fix as an edit. Leave it uncommitted for the developer to
   review, and suggest a test that reproduces it where one fits.
7. When the developer says the fix shipped, `set_issue_status` can mark it
   resolved (it reopens on its own if the crash recurs) or muted. Preview
   first, and pass `confirm: true` only on their yes.

## Rules

- Stack traces can hold user data. Don't paste them anywhere outside this
  session.
- Don't push or commit unless the developer asks.
