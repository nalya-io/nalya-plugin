---
name: setup
description: Set up Nalya in this app. Finds every analytics, feature-flag, experiment and crash tool the app uses, decides which tool Nalya should read for each job (events, errors, flags, experiments, identity), adds and initializes the Nalya SDK, wires the buyer ref to the right tool, and lists the connections to make in Nalya. Use when the developer asks to add, install, integrate or set up Nalya, or asks which tools Nalya should connect for this app.
allowed-tools: Bash(python3:*), Read, Grep, Glob, Edit, Write
---

# Set up Nalya in this app

Nalya reads data **in** from the tools an app already uses, one tool per job,
and the Nalya SDK reports purchases and crashes. An app can mix tools: Mixpanel
for events, Statsig for flags, PostHog for identity. Your job is to find out
which tool does which job in this codebase, add the Nalya SDK, and hand the
owner a short, exact list of what to connect in Nalya.

Read `${CLAUDE_SKILL_DIR}/reference/providers.md` before step 3 and
`${CLAUDE_SKILL_DIR}/reference/sdk.md` before step 4. Outside Claude Code,
`${CLAUDE_SKILL_DIR}` means the folder this SKILL.md is in.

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

Run the detector from the app's root:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/detect_providers.py" .
```

It prints JSON: `platforms`, `providers` (each with the modules found,
`evidence` file:line and `usage` call sites per job), `nalya_sdk` (which SDK
fits the stack), `jobs` (per job: `candidates`, `status`, `intended`,
`nalya_default`, `binding_needed`), `connect` and `routers`.

Then check it against the code, because the detector only sees dependencies
and a few call patterns:

- Open each `evidence` and `usage` line. A dependency that is never
  initialized doesn't count.
- Look for what it can't see: an analytics wrapper class in the app (one
  `track()` that fans out to several tools), SDKs vendored as source, a
  backend that sends events server-side.
- For a multi-job tool (PostHog, Mixpanel, Amplitude), confirm which jobs the
  app really uses it for. PostHog and Mixpanel count for flags and experiments
  only when the code reads a flag from them.
- If `routers` lists Segment or mParticle, ask which destinations it forwards
  to (unless `via-router` modules already show them).
- If the platform list is empty, you're not at the app's root: find it and run
  again.

## 2. Find the app in Nalya

If the Nalya MCP tools are available (`list_apps`, `get_app`, `install_sdk`):
find the app by package name or bundle id with `list_apps`, then `get_app` for
its existing connections, so you don't tell the owner to connect something
twice. A dual-store app is two apps in Nalya: handle both.

If they aren't available, carry on without them and say once that the
owner can connect the Nalya MCP server (the plugin asks for the MCP key when
it's enabled; the key is in Nalya → Settings → MCP keys) to fill in the ingest
key and check connections next time.

## 3. Decide one tool per job

For each job in `jobs`:

- `status: one`: that tool. Done.
- `status: several`: prefer the tool the code calls for that job; if the code
  uses both, ask the developer which one they treat as the source of truth.
- `status: not-readable` or `none`: Nalya can't serve this job from what the
  app uses. Say so in a clause; don't suggest adding a new tool unless asked.
- `errors`: no choice needed. Issues merges every readable source, and the
  Nalya SDK reports crashes itself. Mention Crashlytics or Sentry as "Nalya
  can't read it yet, the SDK covers Issues meanwhile".
- Any tool whose status is `coming`: it's planned; the owner connects it once
  Nalya lists it in Settings → Connections.

Then check `binding_needed`. Nalya serves a job from the first connected tool
in its order (see providers.md) unless the owner binds the job to a tool. If a
job's chosen tool isn't that first one, the owner has to bind it.

- If the Nalya MCP server has a tool for bindings (for example
  `set_data_binding`), propose the bindings as one list and set them only after
  the owner says yes.
- If it doesn't (true today), say plainly which job Nalya would serve from the
  wrong tool and that Nalya can't yet be told otherwise. Don't work around it
  by telling the owner to skip connecting a tool they use.

## 4. Add the Nalya SDK

Skip this step when `nalya_sdk.available` is false (React Native, Expo,
Flutter, Unity): say that the SDK for this stack isn't out yet, that Nalya
still reads the connected tools, and that subscriptions still arrive from the
stores. If the SDK is already in the app, check it instead of adding it again:
version, `init` placement, purchase tracking, buyer ref.

Otherwise, following sdk.md (or `install_sdk`'s output, which wins):

1. Add the dependency the way the app declares its others (version catalog,
   `build.gradle.kts`, `Package.swift`). For an Xcode-only project, give the
   developer the package URL instead of editing `project.pbxproj`.
2. Initialize once, at startup, after the app's other SDKs.
3. Find the app's purchase handling (`PurchasesUpdatedListener`,
   `BillingClient`, StoreKit 2 `product.purchase`, `Transaction.updates`, or a
   billing wrapper) and add the tracking call there. If purchases go through a
   library such as RevenueCat, say where the call would go and ask before
   changing that flow.
4. Wire the buyer ref to the tool chosen for **identity** (providers.md), and
   stamp it on new purchases (`setObfuscatedAccountId` / `appAccountToken`)
   unless the app already uses those for something else.
5. Build if it's quick (`./gradlew :app:compileDebugKotlin`, `swift build`, or
   the project's own command). If you can't build, say so.

## 5. Tell the developer

Keep it short. In this order:

1. **One line**: what you found and changed.
2. **Jobs**: one line per job: the job, the tool, and "live", "coming" or
   "Nalya can't read this one". Mark any job that needs a binding.
3. **Connect in Nalya** (Nalya → the app → Settings → Connections): one line
   per tool still to connect, with the fields it asks for and where in the
   tool to find them (providers.md). Remind them those keys go only in that
   form.
4. **Changed files**, and that nothing is committed.
5. **Open questions**, if any, one at a time.
