---
name: flags-experiments
description: Manage a mobile app's feature flags and A/B experiments through Nalya, in the tool the app already uses for them (PostHog, Amplitude, Mixpanel, Statsig or Firebase Remote Config). Lists flags with their rollout, turns a flag on or off, ramps its rollout percentage, creates or deletes flags, creates A/B experiments as drafts, reads experiment results, launches, pauses or stops an experiment and ships the winning variant, each live change only after the developer approves it. Use when the developer asks about feature flags, rollout percentage, a kill switch, gradual rollout, A/B tests, experiment results or shipping an experiment winner.
---

# Feature flags and experiments with Nalya

This skill works through the tools of the Nalya MCP server
(`https://api.nalya.io/api/mcp`; in Claude Code they're named
`mcp__plugin_nalya_nalya__*`). It needs a Nalya account with the app and its analytics tool connected.
If those tools aren't available, the server isn't signed in: in Claude Code,
tell the developer to run `/mcp`, pick **nalya** and choose **Authenticate**
(Nalya opens in the browser; they click **Allow**); in another agent, point them to `OTHER-AGENTS.md` in
https://github.com/nalya-io/nalya-plugin. Never ask for a key in the chat.

Nalya acts in the app's own analytics tool, so the app's SDK sees each change
on its next flag evaluation. Some tools don't support every action; the tool
result says so.

## Flags

1. `list_apps`, then `list_feature_flags` for the flags, their on/off state
   and rollout.
2. `set_feature_flag` turns a flag on or off or sets its rollout %.
   `create_feature_flag` adds one (disabled at 0% unless told otherwise).
   `delete_feature_flag` removes one. All three are live: tell the developer
   exactly what will change for which users, then pass `confirm: true` only
   on their yes.
3. When the developer adds a flag check in code, read the flag key from
   `list_feature_flags` instead of guessing it.

## Experiments

1. `list_experiments` gives each experiment's split, primary metric and the
   latest results verdict where the tool exposes one.
2. `create_experiment` creates a draft (include a `control` variant; splits
   sum to 100). `manage_experiment` launches, pauses, resumes, stops,
   archives or recalculates results. `ship_experiment_winner` sends one
   variant to 100%.
3. Lifecycle changes and shipping a winner are live and need the developer's
   yes and `confirm: true`. A recalc is safe to run.

## Rules

- Report results as the tool gives them (leading variant, uplift, chance to
  win). Don't call a winner the data doesn't support.
- Never pass `confirm: true` on your own judgment.
