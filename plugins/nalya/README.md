# Nalya plugin for Claude Code

[Nalya](https://nalya.io) is a growth platform for mobile apps on the App Store
and Google Play. This plugin lets Claude Code work with your Nalya account:
read and answer store reviews, improve your store listing, triage crashes, run
feature flags and experiments, ship releases and read in-app purchase revenue,
all from the repository you're working in. It also sets up the Nalya SDK in
your app.

You need a Nalya account with your app connected. Every change that reaches a
store, a live flag or real money is shown to you first and runs only when you
say yes.

## Skills

Claude Code picks these up on its own when you ask about the topic, or you can
ask for one by name.

- **store-reviews**: list and summarize App Store and Google Play reviews,
  draft developer replies, and post a reply once you approve it.
- **aso**: App Store Optimization. Listing snapshot and keyword findings,
  drafted title, subtitle, keyword and description changes with alternative
  wordings, screenshot critique, new listing languages and listing tests.
  Publishes a change only on your yes.
- **crash-triage**: crashes, ANRs and errors ranked by user impact (Google Play
  vitals, PostHog error tracking, Nalya SDK crash reports), with stack traces
  traced into your code and a proposed fix.
- **flags-experiments**: feature flags and A/B experiments in the tool your app
  already uses (PostHog, Amplitude, Mixpanel, Statsig or Firebase Remote
  Config): rollouts, kill switches, results and shipping a winner.
- **releases**: TestFlight, App Review submission, phased release, Play tracks
  and staged rollouts, release notes and version adoption.
- **revenue**: purchases, renewals, cancellations, refunds, subscription health
  and the product catalog, from server-verified store notifications.
- **setup**: use it in your app's repository. It finds the analytics,
  feature-flag, experiment and crash tools the app uses, decides which tool
  Nalya should read for each job (events, errors, flags, experiments,
  identity), adds and initializes the Nalya SDK (iOS, Android, Kotlin
  Multiplatform), and tells you exactly which connections to make in Nalya.
  Changes are left uncommitted for you to review. No secret key is ever
  written into your code.
- **connect**: connects your tools to Nalya. It shows Nalya's Marketplace for
  this app and walks through one tool's setup. A tool that takes a key or a
  sign-in is finished in Nalya's own form in the browser, so no key goes
  through the chat.

## Signing in

The plugin adds the Nalya MCP server (https://api.nalya.io/api/mcp). Sign it in
once from Claude Code's list of MCP servers: Nalya opens in the browser, you
choose which apps it can use and whether it can act or only read, and click
**Allow**. You can turn it off at any time in Nalya. Signed out, the setup
skill still works; it just can't fill in your app's public ingest key or see
which tools you already connected.

## What Nalya does with your tools

Nalya only reads from them. It never sends events to your analytics tools, and
the Nalya SDK sends no usage events of its own: it reports store purchase
proofs and crashes.

## What this plugin sends

- Every skill except setup's local scan talks to Nalya only through the Nalya
  MCP server, signed in as above. Requests carry what you ask for: app ids,
  review text you approve as a reply, listing copy, flag and experiment
  choices, release choices. Nalya then acts in the stores and tools you
  connected in Nalya, and only when a request carries your confirmation.
- The setup skill reads files in your repository and edits only the files it
  tells you about.
- The plugin sends nothing to your analytics or crash tools, and writes no
  secret to your code.

Privacy policy: https://nalya.io/privacy. Terms: https://nalya.io/terms.
Support: support@nalya.io.

## License

MIT. See LICENSE.
