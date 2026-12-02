---
name: aso
description: App Store Optimization (ASO) for an App Store or Google Play listing through Nalya. Shows the live listing and keyword findings, drafts title, subtitle, keyword field and description changes with alternative wordings, rewrites a wording on request, critiques screenshots, suggests new listing languages and screenshot or copy tests, and publishes a change only after the developer approves it. Use when the developer asks about ASO, app store keywords, store ranking, the listing title, subtitle or description, store screenshots, localizing the listing, or store listing A/B tests.
---

# ASO with Nalya

This skill works through the tools of the Nalya MCP server
(`https://api.nalya.io/api/mcp`; in Claude Code they're named
`mcp__plugin_nalya_nalya__*`). It needs a Nalya account with the app connected.
If those tools aren't available, the server isn't signed in: in Claude Code,
tell the developer to run `/mcp`, pick **nalya** and choose **Authenticate**
(Nalya opens in the browser; they click **Allow**); in another agent, point them to `OTHER-AGENTS.md` in
https://github.com/nalya-io/nalya-plugin. Never ask for a key in the chat.

## Read first

1. Find the app with `list_apps` (match the package name or bundle ID in the
   repository, or ask).
2. `get_aso_insights` gives the listing snapshot and, where enabled, keyword
   findings with their evidence. Nalya doesn't report search volumes, so
   don't state any.
3. `get_aso_changes` gives the change Nalya recommends next, the others, what
   is in progress, and anything blocking. `compare_listing_variants` shows the
   other wordings of each change.
4. For downloads and store conversion, use `get_acquisition`.

## Change the listing

- `generate_aso_suggestions` drafts fresh changes. Nothing publishes. It
  replaces undecided drafts, so say that before you run it.
- `refine_aso_suggestion` rewrites one wording as the developer asks
  ("lead with offline mode"). It doesn't publish.
- `decide_aso_suggestion` publishes (`approve`) or skips a wording. Call it
  first without `confirm` to get the preview, show the developer the exact
  before and after text, and pass `confirm: true` only on their yes. On the
  App Store most fields ship with the next app version; say so.

## Graphics, languages and tests

- `list_store_graphics` and `critique_store_graphics` for screenshots and
  icons. `publish_store_graphics` sends approved changes to the store and
  needs the developer's yes and `confirm: true`.
- `suggest_listing_languages`, then `draft_listing_languages` to translate.
- `suggest_listing_tests`, `list_listing_tests` and `manage_listing_test`
  for screenshot-order and copy tests. Starting a test or calling a winner
  changes the live listing: preview first, confirm only on their yes.

## Rules

- Anything that reaches the store listing needs the developer's yes to the
  exact change. Never pass `confirm: true` on your own judgment.
- Keep listing copy truthful to what the app does. Don't add claims about
  other apps.
