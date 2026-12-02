---
name: revenue
description: Read a mobile app's in-app purchase and subscription revenue through Nalya, from server-verified Google Play and App Store notifications. Summarizes purchases, renewals, cancellations and refunds, shows subscription health and churn, lists the live product and subscription catalog, and drafts pricing, trial and win-back suggestions without changing the store. Use when the developer asks about in-app purchase or subscription revenue, renewals, churn, cancellations, refunds, the product catalog, pricing or trials.
---

# Revenue with Nalya

This skill works through the tools of the Nalya MCP server
(`https://api.nalya.io/api/mcp`; in Claude Code they're named
`mcp__plugin_nalya_nalya__*`). It needs a Nalya account with the app connected and the Nalya SDK reporting purchases.
If those tools aren't available, the server isn't signed in: in Claude Code,
tell the developer to run `/mcp`, pick **nalya** and choose **Authenticate**
(Nalya opens in the browser; they click **Allow**); in another agent, point them to `OTHER-AGENTS.md` in
https://github.com/nalya-io/nalya-plugin. Never ask for a key in the chat.

## Read

- `get_revenue_summary`: purchases, renewals and cancellations over the last
  30 days.
- `get_subscription_health`: new versus lost subscribers, refunds and a
  churn proxy.
- `list_purchases`: individual verified events.
- `get_monetization_catalog`: in-app products and subscriptions. Nalya
  doesn't read App Store prices yet; say so if asked.

## Suggestions

`generate_monetization_suggestions` drafts pricing, trial, win-back, offer
and bundle ideas, and `list_monetization_suggestions` reads them. They change
nothing in the store. `decide_monetization_suggestion` records the
developer's approve or skip (preview first, `confirm: true` on their yes);
pricing itself is changed in Play Console or App Store Connect.

## Refunds

`refund_purchase` moves real money and can't be undone (Google Play only).
Call it only when the developer asks to refund a specific purchase, after
you've shown them the purchase and the amount, and with their yes.

## Rules

- Give exact counts as the tools return them. Don't extrapolate revenue.
- Never pass `confirm: true` on your own judgment.
