---
name: releases
description: Ship mobile app releases to Google Play and the App Store through Nalya. Shows each Play track and staged rollout, App Store versions, App Review state, TestFlight builds, phased release and version adoption; rewrites release notes into store-ready copy; promotes a build or changes its staged rollout on Google Play; submits a TestFlight build to App Review; pauses, resumes or completes a phased release. Every store change waits for the developer's approval. Use when the developer asks about releasing, shipping or rolling out an app version, staged rollout, Play tracks, TestFlight, App Review submission, phased release, release notes or version adoption.
---

# Releases with Nalya

This skill works through the tools of the Nalya MCP server
(`https://api.nalya.io/api/mcp`; in Claude Code they're named
`mcp__plugin_nalya_nalya__*`). It needs a Nalya account with the app's store account connected.
If those tools aren't available, the server isn't signed in: in Claude Code,
tell the developer to run `/mcp`, pick **nalya** and choose **Authenticate**
(Nalya opens in the browser; they click **Allow**); in another agent, point them to `OTHER-AGENTS.md` in
https://github.com/nalya-io/nalya-plugin. Never ask for a key in the chat.

## Read first

1. `list_apps`, then `list_releases`: Play tracks with version codes and
   rollout %, or App Store versions, review state, TestFlight builds and
   phased release, plus adoption by version.
2. `get_release` for one Play track in detail.

## Release notes

`rephrase_release_notes` turns rough notes (or a summary you write from the
commits since the last release tag) into store-ready copy. It saves nothing.
Show the text to the developer before using it.

## Store changes

- **Google Play:** `promote_release` moves a build onto a track or changes
  the staged-rollout fraction. Production can't be undone.
- **App Store:** `submit_for_review` sends a TestFlight build to App Review
  with its release notes and any queued listing copy. `set_phased_release`
  pauses, resumes or completes the phased release.

Each of these commits live to the store and needs a full-tier key. Before
calling with `confirm: true`, tell the developer exactly what will happen
(build, track or version, rollout %, notes) and wait for their yes.

## Rules

- Never pass `confirm: true` on your own judgment.
- If adoption or crash numbers look worse for the new version, say so before
  a rollout increase and offer to check `list_issues`.
