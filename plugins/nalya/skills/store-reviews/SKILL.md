---
name: store-reviews
description: Read, summarize and reply to App Store and Google Play reviews of a mobile app through Nalya. Lists reviews by rating, version, language or unanswered state, sums up what users complain about or like, drafts developer replies, and posts a reply only after the developer approves it. Use when the developer asks about their app's store reviews, ratings, what users are saying, review themes, or wants to answer or reply to reviews.
---

# Store reviews with Nalya

This skill works through the tools of the Nalya MCP server
(`https://api.nalya.io/api/mcp`; in Claude Code they're named
`mcp__plugin_nalya_nalya__*`). It needs a Nalya account with the app connected.
If those tools aren't available, the server isn't signed in: in Claude Code,
tell the developer to run `/mcp`, pick **nalya** and choose **Authenticate**
(Nalya opens in the browser; they click **Allow**); in another agent, point them to `OTHER-AGENTS.md` in
https://github.com/nalya-io/nalya-plugin. Never ask for a key in the chat.

## Steps

1. Find the app with `list_apps`. If there are several, match the package
   name or bundle ID from the repository, or ask which one.
2. If the developer wants the newest reviews, run `sync_reviews` first. It's
   safe at any time.
3. Read with `list_reviews` (filter by rating, version, language or
   unanswered) and `get_review` for one review in full. For "what are people
   saying", use `summarize_reviews` and give the themes with a few quotes.
4. To answer a review, call `reply_to_review` **without** `confirm`. It
   returns a draft. Show the developer the review and the draft word for word.
5. Post only when the developer says to, by calling `reply_to_review` with
   the approved text and `confirm: true`. A posted reply is public on the
   store. If they'd rather not answer, `skip_review` marks it as left
   unanswered (reversible).

## Rules

- Never pass `confirm: true` on your own judgment. Every live reply needs the
  developer's yes to that exact text.
- When a review points to a bug, offer to look for it in the code, and to
  check `list_issues` (see the crash-triage skill) for a matching crash.
- Posting needs an actions-tier key. If the tool says the key can't post,
  say so and leave the draft with the developer.
