---
name: setup
description: Set up Nalya in this app. Finds every analytics, feature-flag, experiment and crash tool the app uses, decides which tool Nalya should read for each job (events, errors, flags, experiments, identity), adds and initializes the Nalya SDK, wires the buyer ref to the right tool, lists the connections to make in Nalya (the `connect` skill then makes them), and suggests other connectors the codebase already uses (subscriptions, attribution, crash reporting, CI, localization, AI coding tools). Use when the developer asks to add, integrate or set up Nalya, or asks which tools Nalya should connect for this app.
allowed-tools: Read, Grep, Glob
---

# Set up Nalya in this app

Nalya reads data **in** from the tools an app already uses, one tool per job,
and the Nalya SDK reports purchases and crashes. An app can mix tools: Mixpanel
for events, Statsig for flags, PostHog for identity. Your job is to find out
which tool does which job in this codebase, add the Nalya SDK, and hand the
owner a short, exact list of what to connect in Nalya.

This skill's folder has three reference files. Read reference/signatures.md
before step 1, reference/providers.md before step 3 and reference/sdk.md
before step 4.

## Rules

- **No secret ever goes in code, config, the repo or the chat**: not the Nalya
  MCP key (`vq_…`), not a vendor secret, service account or management key.
  Those are typed by the owner into Nalya's own forms. If you find one already
  committed in the app, say so and suggest rotating it; don't move it around.
- The Nalya **ingest key** (`lo_pub_…`) is public by design and ships in the
  app. Put it where the app keeps its other client SDK keys.
- Don't remove, replace or reconfigure the app's existing tools, and add no
  code that sends events to them. Nalya only reads.
- Leave every change uncommitted for the developer to review. Don't push.
- Don't guess a job you can't see. Ask the developer one question at a time,
  only where the answer changes what you write or what they connect.

## 1. Find the tools

Scan the app from its root with Glob, Grep and Read, following
reference/signatures.md:

1. Glob for the dependency files it lists and work out the platforms. If there
   are none, you're not at the app's root: find it first.
2. Grep those files for each tool's signatures. Note every tool found, its
   modules (and so the jobs it can do), and the file and line of each hit.
3. Grep the app's sources for the usage patterns of the tools you found:
   flag reads and the identify call.
4. Glob and Grep for the other connectors (dependency signatures and repo
   files) for step 5.

Then check what you found against the code, because signatures only show
dependencies and a few call patterns:

- Open each hit. A dependency that is never initialized doesn't count.
- Look for what a text search misses: an analytics wrapper class in the app
  (one `track()` that fans out to several tools), SDKs vendored as source, a
  backend that sends events server-side.
- For a multi-job tool (PostHog, Mixpanel, Amplitude), confirm which jobs the
  app really uses it for. PostHog and Mixpanel count for flags and experiments
  only when the code reads a flag from them.
- If Segment or mParticle is there, ask which destinations it forwards to,
  unless destination plugins or kits in the code already show them.

## 2. Find the app in Nalya

If the Nalya MCP tools are available (`list_apps`, `get_app` and the SDK tool):
find the app by package name or bundle id with `list_apps`, then `get_app` for
its existing connections, so you don't tell the owner to connect something
twice. A dual-store app is two apps in Nalya: handle both.

If they aren't available, the Nalya server isn't signed in. Carry on without
it, and say once that the developer can sign it in from Claude Code's MCP
server list (then **Allow** in the browser) so the ingest key and existing
connections are filled in next time.

## 3. Decide one tool per job

For each job, the **candidates** are the tools found with a module that can do
it (leave PostHog and Mixpanel out of flags and experiments unless the code
reads a flag from them). Look up what Nalya can read from each candidate in
the table in reference/providers.md: live, coming and partial are readable.

- One readable candidate: that tool. Done.
- Several: prefer the tool the code calls for that job; if the code uses both,
  ask the developer which one they treat as the source of truth.
- Candidates, but none readable, or no candidate: Nalya can't serve this job
  from what the app uses. Say so in a clause; don't suggest adding a new tool
  unless asked.
- **errors**: no choice needed. Issues merges every readable source, and the
  Nalya SDK reports crashes itself. Mention Crashlytics or Sentry as "Nalya
  can't read it yet as a job source, the SDK covers Issues meanwhile" (both are
  still crash connectors in step 5).
- A tool whose status is coming: it's planned; the owner connects it once
  Nalya lists it on the app's Connections page in Nalya.

The tools to connect are every tool that is readable for at least one job.

Then check **bindings**. Nalya serves a job from the first connected tool, in
the order in reference/providers.md, that can do it, unless the owner binds the
job to a tool. Among the tools to connect, find that first one for each job.
If the job's chosen tool isn't it, or the job had several candidates, the
owner has to bind it.

- If the Nalya MCP server has a tool for bindings (for example
  `set_data_binding`), propose the bindings as one list and set them only after
  the owner says yes.
- If it doesn't (true today), say plainly which job Nalya would serve from the
  wrong tool and that Nalya can't yet be told otherwise. Don't work around it
  by telling the owner to skip connecting a tool they use.

## 4. Add the Nalya SDK

Skip this step when there's no SDK for the stack (React Native, Expo, Flutter,
Unity): say that the SDK for this stack isn't out yet, that Nalya still reads
the connected tools, and that subscriptions still arrive from the stores. If
the SDK is already in the app, check it instead of adding it again: version,
`init` placement, purchase tracking, buyer ref.

Otherwise, following reference/sdk.md (the Nalya SDK tool, when available, gives only the app's ingest key):

1. Add the Nalya SDK the way the app declares its other libraries. When the
   iOS project is managed only in Xcode, tell the developer to add the Swift
   package there rather than editing the Xcode project file.
2. Initialize once, at startup, after the app's other SDKs.
3. Find the app's purchase handling (`PurchasesUpdatedListener`,
   `BillingClient`, StoreKit 2 `product.purchase`, `Transaction.updates`, or a
   billing wrapper) and add the tracking call there. If purchases go through a
   library such as RevenueCat, say where the call would go and ask before
   changing that flow.
4. Wire the buyer ref to the tool chosen for **identity** (reference/providers.md),
   and stamp it on new purchases (`setObfuscatedAccountId` /
   `appAccountToken`) unless the app already uses those for something else.
5. Run the project's own build if it's quick and you can; otherwise say so
   and ask the developer to run it.

## 5. Suggest more connectors

Beyond the five jobs, Nalya connects to tools that feed its other screens.
reference/signatures.md lists them with a status, the screen whose "Connect …"
menu lists them, and what Nalya does with them.

- Check each hit as in step 1: an SDK that is declared but never initialized,
  or a CI file nobody runs, doesn't count.
- Status connect: suggest connecting it from that screen.
- Status request: it's in that screen's Connect menu as a Request. Suggest
  the owner press it: requests decide what Nalya builds next.
- Status planned: on Nalya's plan, not in any menu yet. Mention it in one
  clause at most, and only if it's clearly in use.
- AI coding tools (Claude Code, GitHub Copilot, Cursor, Codex): Nalya can hand
  a crash or review finding to the one the team already uses and follow the
  fix PR to release. Suggest the one the repo shows; if several, list them
  once.
- ASO tools (AppTweak, AppFollow, Sensor Tower…) never show in code. If the
  Nalya MCP tools show no ASO connection, ask once whether the team pays for
  one. AppTweak and AppFollow connect from ASO › Connect ASO tool; the rest are
  Requests there.
- Don't suggest a tool the app doesn't use, and don't suggest adding one.
- If `get_app` already shows a connection, skip it.

## 6. Tell the developer

Keep it short. In this order:

1. **One line**: what you found and changed.
2. **Jobs**: one line per job: the job, the tool, and "live", "coming" or
   "Nalya can't read this one". Mark any job that needs a binding.
3. **Connect in Nalya** (the app's Connections page in Nalya): one line per
   tool still to connect, with the fields it asks for and where in the tool to
   find them (reference/providers.md). Remind them those keys go only in that
   form.
4. **More connectors**: one line per suggestion worth acting on: the tool, the
   screen to connect or request it from, and what Nalya does with it. Planned
   ones in one closing clause, if any.
5. **Changed files**, and that nothing is committed.
6. **Open questions**, if any, one at a time.
