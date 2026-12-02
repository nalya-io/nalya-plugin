# Nalya plugin for Claude Code

[Nalya](https://nalya.io) is a growth platform for mobile apps on the App Store and Google Play.
This plugin lets Claude Code work with your Nalya account: read and answer
store reviews, improve your store listing, triage crashes, run feature flags
and experiments, ship releases and read in-app purchase revenue, all from the
repository you're working in. It also sets up the Nalya SDK in your app.

You need a Nalya account with your app connected. Every change that reaches a
store, a live flag or real money is shown to you first and runs only when you
say yes.

## Skills

Claude Code picks these up on its own when you ask about the topic, or you
can run them by name.

- **`/nalya:store-reviews`**: list and summarize App Store and Google Play
  reviews, draft developer replies, and post a reply once you approve it.
- **`/nalya:aso`**: App Store Optimization. Listing snapshot and keyword
  findings, drafted title, subtitle, keyword and description changes with
  alternative wordings, screenshot critique, new listing languages and
  listing tests. Publishes a change only on your yes.
- **`/nalya:crash-triage`**: crashes, ANRs and errors ranked by user impact
  (Google Play vitals, PostHog error tracking, Nalya SDK crash reports),
  with stack traces traced into your code and a proposed fix.
- **`/nalya:flags-experiments`**: feature flags and A/B experiments in the
  tool your app already uses (PostHog, Amplitude, Mixpanel, Statsig or
  Firebase Remote Config): rollouts, kill switches, results and shipping a
  winner.
- **`/nalya:releases`**: Play tracks and staged rollouts, TestFlight, App
  Review submission, phased release, release notes and version adoption.
- **`/nalya:revenue`**: purchases, renewals, cancellations, refunds,
  subscription health and the product catalog, from server-verified store
  notifications.
- **`/nalya:setup`**: run it in your app's repository. It finds every
  analytics, feature-flag, experiment and crash tool the app uses (PostHog,
  Amplitude, Mixpanel, Statsig, Firebase, Segment, mParticle, AppMetrica,
  Sentry, Crashlytics, LaunchDarkly), decides which tool Nalya should read for
  each job (events, errors, flags, experiments, identity), adds and
  initializes the Nalya SDK (Android, iOS, Kotlin Multiplatform), wires the
  buyer ref to your identity tool, and tells you exactly which connections to
  make in Nalya → Settings → Connections. Changes are left uncommitted for you
  to review. No secret key is ever written into your code.
- **Nalya MCP server**: the plugin registers `https://api.nalya.io/api/mcp`.
  Sign in once: run `/mcp`, pick **nalya**, choose **Authenticate**, and click
  **Allow** on the Nalya page that opens. You choose which apps it can use and
  whether it can act or only read. Claude Code keeps the sign-in; turn it off
  any time in Nalya → Settings → MCP keys. Signed out, the setup skill still
  works; it just can't fill in your ingest key or see which tools you already
  connected.

## Install

```
/plugin marketplace add nalya-io/nalya-plugin
/plugin install nalya@nalya
```

Or from a terminal: `claude plugin marketplace add nalya-io/nalya-plugin` then
`claude plugin install nalya@nalya`.

Then open your app's repository in Claude Code and run `/nalya:setup`, or just
ask "set up Nalya in this app". After that, ask things like "what are people
saying in my reviews this week?", "what's my top crash?" or "ramp the new
checkout flag to 20%".

## What Nalya does with your tools

Nalya only reads from them. It never sends events to your analytics tools, and
the Nalya SDK sends no usage events of its own: it reports store purchase
proofs and crashes. See `skills/setup/reference/providers.md` for what Nalya
reads from each tool today.

## Other coding agents

The Nalya MCP server and these skills also work in Cursor, OpenAI Codex, VS
Code with GitHub Copilot, Gemini CLI and Windsurf. Setup for each is in
`OTHER-AGENTS.md` at https://github.com/nalya-io/nalya-plugin.

## What this plugin runs, sends and fetches

- **Nalya MCP server** (`https://api.nalya.io/api/mcp`): every skill except
  `setup`'s local search talks to Nalya only through this server, with the MCP
  key you enter (kept in your system keychain). Requests carry what you ask
  for: app ids, review text you approve as a reply, listing copy, flag and
  experiment settings, release choices. Nalya then acts in the stores and
  tools you connected in Nalya, and only when a tool call carries your
  confirmation.
- **Local commands**: `setup` only searches and reads files in your
  repository, then edits the files it tells you about; it runs your build
  command if that's quick.
- Nothing is sent to your analytics or crash tools by the plugin, and no
  secret is written to your code.

Privacy policy: https://nalya.io/privacy. Terms: https://nalya.io/terms.
Support: support@nalya.io.

## License

MIT. See `LICENSE`.
