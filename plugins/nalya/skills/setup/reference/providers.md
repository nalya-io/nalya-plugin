# Tools Nalya reads, per job

Nalya only **reads** from these tools. It never sends events to them, and the
Nalya SDK sends no usage events of its own. Each app connects as many tools as
it uses, and each job is served by one tool.

Status: **live** = Nalya reads it today. **coming** = being built; connect it
once Nalya lists the tool on the app's Connections page in Nalya. **partial** = a reduced
mode, because the vendor's API only allows part of the job. **no** = Nalya
can't read this job from the tool.

| Tool | events | errors | flags | experiments | identity |
|---|---|---|---|---|---|
| PostHog | live | live | live | live | live |
| Amplitude | live | no | live (needs Experiment management key) | live (same key) | live |
| Mixpanel | live (no funnels) | no | live | live (no results in Nalya) | live |
| Statsig | no | no | live (on/off gates) | live | no |
| Firebase (GA4, Remote Config) | live (no funnels) | no (Crashlytics has no API) | live (Remote Config, on/off) | no (A/B Testing has no API) | no |
| Segment | partial (event catalog only, needs Unify) | no | no | no | live |
| mParticle | no | no | no | no | live (no purchase journey) |
| AppMetrica | live (behind a Nalya flag, no funnels) | no | no | no | no |
| Sentry, Crashlytics, LaunchDarkly | not yet: tell the owner, don't ask them to connect |

**errors** is the exception to "one tool per job": the Issues module merges
every source it can read. The Nalya SDK itself reports crashes and handled
errors, so an app with the Nalya SDK always has Issues, whatever else it uses.

## How Nalya picks a tool for a job

For each job Nalya uses, in order:

1. the connection the owner bound to that job, if that tool can serve it;
2. otherwise the first connected tool, in this order, that can:
   PostHog, Amplitude, Mixpanel, Statsig, Firebase, Segment, mParticle, AppMetrica.

So when an app uses Mixpanel for events and Statsig for flags, Nalya serves
flags from **Mixpanel** (it comes first and can do flags) until the owner picks
Statsig for flags on the app's Connections page in Nalya, under which tool
does each job. Step 3 of the skill calls this a binding.

## Connecting each tool (the app's Connections page in Nalya)

The owner types these into Nalya's form themselves. They never go in code, in
the repo, in chat, or in a message to anyone.

- **PostHog**: the PostHog card signs in with PostHog (OAuth). Nothing to copy.
- **Amplitude**: data region (US or EU), Project ID, API key and Secret key
  (in Amplitude's organization pages, Projects, then the project). For flags
  and experiments also the Experiment management key (the Management API page
  of Amplitude Experiment). An app that uses only Amplitude Experiment still connects
  the Amplitude project its experiments live in.
- **Mixpanel**: data region (US, EU or India), Project ID (the number after
  `project/` in the Mixpanel address), Workspace ID (the number after
  `view/`), and a service account's username and secret (the organization's
  Service accounts page; give it access to the project).
- **Statsig**: a Console API key (the project's Keys & Environments page;
  it starts with `console-`).
- **Firebase**: the Google Analytics property ID, and a service account key
  file (the Firebase project's Service accounts tab). Add the account as a Viewer on
  the GA property and give it the Remote Config Admin role.
- **Segment**: data region, the Unify space ID and a Profile API access token
  (the API access page of the Unify space); for the event catalog, also a
  Public API token.
- **mParticle**: Org, Account and Workspace IDs, and a Profile API client ID
  and secret (mParticle's API keys page); for email search, also the server
  input key and secret.
- **AppMetrica**: only shows once Nalya turns on its flag. The Application ID
  and an OAuth token with the `appmetrica:read` scope.

Connections are per app in Nalya. A dual-store app (separate Android and iOS
apps in Nalya) connects each tool on each.

## Buyer ref: making "who bought" work

Nalya matches a store purchase to a person through the SDK's **buyer ref**. It
has to be the same id the identity tool knows, or the lookup finds nobody. It
must be opaque (an auth uid or the tool's own id, never an email or a name) and
at most 64 characters.

Wire it to the tool chosen for **identity**:

| Identity tool | Android (Kotlin) | iOS (Swift, NalyaSDK) |
|---|---|---|
| PostHog | nothing: the SDK detects PostHog's distinct id | `Nalya.setBuyerRefProvider { PostHogSDK.shared.getDistinctId() }` |
| Amplitude | `Nalya.setBuyerRefProvider { amplitude.getUserId() }` | `Nalya.setBuyerRefProvider { amplitude.getUserId() }` |
| Mixpanel | `Nalya.setBuyerRefProvider { mixpanel.distinctId }` | `Nalya.setBuyerRefProvider { Mixpanel.mainInstance().distinctId }` |
| Segment | `Nalya.setBuyerRefProvider { analytics.userId() }` | `Nalya.setBuyerRefProvider { analytics.userId }` |
| mParticle | `Nalya.setBuyerRefProvider { MParticle.getInstance()?.Identity()?.currentUser?.id?.toString() }` | `Nalya.setBuyerRefProvider { MParticle.sharedInstance().identity.currentUser?.userId.stringValue }` |
| AppMetrica | the same id the app passes to `setUserProfileID` | same |
| none, or the app has its own user ids | `Nalya.setBuyerRef(uid)` after sign-in, `setBuyerRef(null)` on sign-out | same |

Check each call against the vendor SDK version the app actually uses (its
sources are in the Gradle cache, Pods or the package checkout), and use the
instance the app already holds rather than a new one.

- **Amplitude** matches on the exact Amplitude **user id**, so it only works
  when the app calls `setUserId`. If it never does, say identity won't match
  until it does, and leave the buyer ref on the app's own uid.
- If the identity tool's id is an email (some apps identify with one), don't
  use it. Use the app's auth uid with `setBuyerRef`, and tell the owner.
- Kotlin Multiplatform on iOS has no reflection: set the provider from Kotlin
  through the app's Swift bridge.

Server-side purchases (subscription renewals, refunds) can't carry the SDK's
ref, so also stamp it on the purchase itself:

- Android: `BillingFlowParams.newBuilder()…apply { Nalya.buyerRef()?.let(::setObfuscatedAccountId) }`
- iOS: purchase options `Nalya.buyerRefUuid().map { [.appAccountToken($0)] } ?? []`

Only add these where the app doesn't already set an obfuscated account id or
an `appAccountToken` for something else; if it does, leave it and tell the owner.

## Routers (Segment, mParticle)

Segment and mParticle forward events to other tools. When the app uses a
router, the events may live in a destination the app code never names (set up
in the router's dashboard). Ask the developer which destinations are on, and
treat each as a tool the app uses for events (and identity, if user ids are
forwarded). Destinations wired in code (Segment destination plugins, mParticle
kits) are listed in reference/signatures.md as via-router modules.
