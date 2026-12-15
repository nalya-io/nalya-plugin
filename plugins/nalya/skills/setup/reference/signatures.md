# Finding the tools in a codebase

How to tell, with Glob, Grep and Read, which tools an app depends on and which
jobs it uses them for. Every signature below is a plain text fragment: search
for it case-sensitively, and note the file and line of each hit as evidence.

## Where to look

Dependencies are declared in these files. Search them first:

- Android and Kotlin Multiplatform: each module's build script (`build.*` at
  the module root, usually `.kts`) and the version catalog (`libs.versions.toml`).
  A catalog may split a coordinate into `group = "com.mixpanel.android"` and
  `name = "mixpanel-android"`, so search for the group or the name on its own
  when the full `group:name` doesn't match.
- iOS: the dependency manifests at the project root,
  `Package.swift`, `Package.resolved`, and the Xcode project file
  (`project.pbxproj`, which names Swift packages by `productName = …` and by
  their repository address).
- React Native and Expo: the JavaScript manifest at the project root and the
  Expo app config.
- Flutter: the Dart manifest at the project root.

Skip generated and third-party folders: third-party libraries, build output,
caches and vendored code (`build`, `.build`, `DerivedData`,
`.dart_tool`, `vendor`, `dist`, `.next`, `.expo` and the like).

Call sites (the usage patterns further down) are in the app's own sources:
`.kt`, `.java`, `.swift`, `.m`, `.ts`, `.tsx`, `.js`, `.dart`, `.cs`.

## Platforms

| Platform | Sign |
|---|---|
| Android | a module build script applies `com.android.application` (or `androidApplication`, `android.application`) |
| Kotlin Multiplatform | a build script or the catalog has `kotlin("multiplatform")`, `org.jetbrains.kotlin.multiplatform` or `kotlinMultiplatform` |
| iOS | a `project.pbxproj` |
| React Native | `react-native` in the dependencies of the JavaScript manifest |
| Expo | `expo` in the dependencies of the JavaScript manifest |
| Flutter | a Dart manifest with a `flutter:` section and `sdk: flutter` |
| Unity | a `ProjectVersion.txt` (Unity keeps it in the project's configuration folder, next to `Assets`) |

If you find no platform at all, you're not at the app's root: find it first.

## Which Nalya SDK fits

- React Native, Expo, Flutter or Unity anywhere in the app: no Nalya SDK for
  this stack yet. Nalya still reads every connected tool, and subscriptions
  still arrive from the stores' server notifications.
- Kotlin Multiplatform: `io.nalya:nalya` in `commonMain`, for Android and iOS.
- Android: `io.nalya:nalya-android`.
- iOS: the `NalyaSDK` Swift package, https://github.com/nalya-io/nalya-swift
- Neither Android nor iOS found: you're not at the app's root.

## Tools and the jobs each module can do

The jobs are events, errors, flags, experiments and identity. A module says
which jobs the app *can* use the tool for; the usage patterns below confirm it.

| Tool | Module | Jobs | Signatures in dependency files |
|---|---|---|---|
| PostHog | posthog | events, identity, errors, flags, experiments | `com.posthog`, `posthog-android`, `'PostHog'` (iOS manifest), `PostHog/posthog-ios`, `posthog-ios`, `posthog-react-native`, `posthog_flutter` |
| Amplitude | analytics | events, identity | `com.amplitude:analytics-android`, `com.amplitude:android-sdk`, `'Amplitude'`, `'AmplitudeSwift'`, `amplitude/Amplitude-Swift`, `amplitude/Amplitude-iOS`, `@amplitude/analytics-react-native`, `@amplitude/react-native`, `amplitude_flutter` |
| Amplitude | experiment | flags, experiments | `com.amplitude:experiment-android-client`, `'AmplitudeExperiment'`, `amplitude/experiment-ios-client`, `@amplitude/experiment-react-native-client`, `amplitude_experiment` |
| Mixpanel | mixpanel | events, identity, flags, experiments | `com.mixpanel.android:mixpanel-android`, `'Mixpanel'`, `'Mixpanel-swift'`, `mixpanel/mixpanel-swift`, `mixpanel/mixpanel-iphone`, `mixpanel-react-native`, `mixpanel_flutter` |
| Statsig | statsig | flags, experiments | `com.statsig:android-sdk`, `com.statsig:android-local-eval`, `'Statsig'` (iOS manifest), `statsig-io/statsig-kit`, `statsig-io/ios-sdk`, `@statsig/react-native-bindings`, `@statsig/expo-bindings`, `statsig-react-native`, `statsig:` (Dart manifest) |
| Firebase | analytics | events | `firebase-analytics`, `'FirebaseAnalytics'`, `Firebase/Analytics`, `productName = FirebaseAnalytics`, `@react-native-firebase/analytics`, `firebase_analytics` |
| Firebase | remote-config | flags | `firebase-config`, `'FirebaseRemoteConfig'`, `Firebase/RemoteConfig`, `productName = FirebaseRemoteConfig`, `@react-native-firebase/remote-config`, `firebase_remote_config` |
| Firebase Crashlytics | crashlytics | errors | `firebase-crashlytics`, `com.google.firebase.crashlytics`, `'FirebaseCrashlytics'`, `Firebase/Crashlytics`, `productName = FirebaseCrashlytics`, `@react-native-firebase/crashlytics`, `firebase_crashlytics` |
| Segment (router) | segment | events, identity | `com.segment.analytics.kotlin`, `com.segment.analytics.android`, `segmentio/analytics-swift`, `segmentio/analytics-ios`, `'Segment'` (iOS manifest), `'Analytics'` (iOS manifest), `@segment/analytics-react-native`, `segment_analytics` |
| mParticle (router) | mparticle | events, identity | `com.mparticle:android-core`, `mParticle-Apple-SDK`, `mparticle-apple-sdk`, `react-native-mparticle`, `mparticle_flutter_sdk` |
| AppMetrica | appmetrica | events, errors, identity | `io.appmetrica.analytics:analytics`, `com.yandex.android:mobmetricalib`, `AppMetricaAnalytics`, `YandexMobileMetrica`, `appmetrica-sdk-ios`, `@appmetrica/react-native-analytics`, `appmetrica_plugin` |
| Sentry | sentry | errors | `io.sentry:sentry-android`, `'Sentry'` (iOS manifest), `getsentry/sentry-cocoa`, `@sentry/react-native`, `sentry_flutter` |
| LaunchDarkly | launchdarkly | flags, experiments | `com.launchdarkly:launchdarkly-android-client-sdk`, `'LaunchDarkly'` (iOS manifest), `launchdarkly/ios-client-sdk`, `launchdarkly-react-native-client-sdk`, `@launchdarkly/react-native-client-sdk`, `launchdarkly_flutter_client_sdk` |
| Nalya SDK | sdk | errors | `io.nalya:nalya`, `io.nalya:nalya-android`, `nalya-io/nalya-swift`, `tapet-app/nalya-swift`, `io.verqu:verqu-android`; in code, `import io.nalya.sdk` or `import NalyaSDK` |

In iOS manifests the library name may be in single or double quotes; search
for it either way.

### Destinations wired through a router

Segment destination plugins and mParticle kits send events to a tool without
that tool's own SDK. They count as a **via-router** module of the destination:

| Destination | Jobs | Signatures |
|---|---|---|
| Amplitude | events, identity | `analytics-kotlin-amplitude`, `destinations:amplitude`, `analytics-swift-amplitude`, `plugin-amplitude-session`, `android-amplitude-kit`, `mParticle-Amplitude` |
| Mixpanel | events, identity | `analytics-kotlin-mixpanel`, `destinations:mixpanel`, `analytics-swift-mixpanel`, `plugin-mixpanel`, `android-mixpanel-kit`, `mParticle-Mixpanel` |
| Firebase | events | `analytics-kotlin-firebase`, `destinations:firebase`, `analytics-swift-firebase`, `plugin-firebase`, `android-firebase-kit`, `android-google-analytics-firebase-kit`, `mParticle-Google-Analytics-Firebase` |
| AppMetrica | events, identity | `android-appmetrica-kit`, `mParticle-AppMetrica` |

## Usage patterns in code

Search the app's sources only for tools found above. A hit shows the app really
uses the tool for that job, or which id it treats as the signed-in user.

| Tool | Flags and experiments | Identity |
|---|---|---|
| PostHog | `isFeatureEnabled`, `getFeatureFlag`, `getFeatureFlagPayload`, `useFeatureFlag`, `reloadFeatureFlags` | `.identify(` on PostHog |
| Amplitude | an Experiment client's `fetch(` or `variant(`, or `.variant("` | `setUserId` or `userId =` on Amplitude |
| Mixpanel | `getVariant(`, `isEnabled(`, `loadFlags(`, `areFlagsReady(`, `.flags.` | `.identify(` on Mixpanel |
| Statsig | `checkGate(`, `getFeatureGate(`, `useGate(`, `getExperiment(`, `useExperiment(`, `getDynamicConfig(` | `Statsig.updateUser(` or `Statsig.initialize(` |
| Firebase | Remote Config `fetchAndActivate`, `getBoolean`, `getString`, `configValue` | `setUserId(` |
| Segment | | `.identify(` on analytics |
| mParticle | | `MParticle…identity` |
| AppMetrica | | `setUserProfileID` |
| LaunchDarkly | `boolVariation(`, `stringVariation(`, `jsonVariation(`, `variation(` | |

PostHog and Mixpanel count as a flags or experiments candidate only when the
code reads a flag from them. Without such a call, an app that uses PostHog for
events and Statsig for flags isn't told PostHog does flags.

## Other connectors to suggest

Beyond the five jobs, Nalya connects tools that feed its other screens.
**Status**: *connect* = connect it today from that screen's Connect menu;
*request* = in that Connect menu as a Request (one click tells the Nalya team);
*planned* = on Nalya's plan, not in any menu yet.

### Found in dependency files

| Tool | Status | Screen | What Nalya does with it | Signatures |
|---|---|---|---|---|
| RevenueCat | connect | Revenue | trials, churn and offerings next to store sales | `com.revenuecat.purchases`, `RevenueCat/purchases-ios`, `'RevenueCat'` (iOS manifest), `react-native-purchases`, `purchases_flutter`, `purchases-kmp`, `revenuecat-kmp` |
| Adapty | connect | Revenue | subscriptions and paywall test results | `io.adapty`, `adaptyteam/AdaptySDK-iOS`, `'Adapty'` (iOS manifest), `react-native-adapty`, `adapty_flutter` |
| Superwall | connect | Revenue | paywall experiments and conversion | `com.superwall.sdk`, `Superwall-iOS`, `SuperwallKit`, `@superwall/react-native-superwall`, `superwallkit_flutter` |
| Qonversion | connect | Revenue | subscription analytics | `io.qonversion`, `qonversion/qonversion-ios-sdk`, `'Qonversion'` (iOS manifest), `react-native-qonversion`, `qonversion_flutter` |
| Sentry | connect | Issues | crash-free rate per release on both stores | the Sentry signatures above |
| Bugsnag | connect | Issues | stability score and crashes per release | `com.bugsnag:bugsnag-android`, `bugsnag/bugsnag-cocoa`, `'Bugsnag'` (iOS manifest), `@bugsnag/react-native`, `bugsnag_flutter` |
| Firebase Crashlytics | connect | Issues | crashes per version next to the Firebase connection | the Crashlytics signatures above |
| AppsFlyer | connect | Revenue | organic vs paid acquisition, so ASO changes are measured on organic | `com.appsflyer:af-android-sdk`, `AppsFlyerFramework`, `AppsFlyerLib`, `react-native-appsflyer`, `appsflyer_sdk` |
| Adjust | connect | Revenue | organic vs paid acquisition, so ASO changes are measured on organic | `com.adjust.sdk:adjust-android`, `adjust/ios_sdk`, `'Adjust'` (iOS manifest), `react-native-adjust`, `adjust_sdk` |
| Branch | connect | Revenue | attribution and deep links | `io.branch.sdk.android`, `BranchMetrics/ios-branch-deep-linking`, `'Branch'` (iOS manifest), `react-native-branch`, `flutter_branch_sdk` |
| Intercom | connect | Reviews | support ticket themes next to review themes | `io.intercom.android`, `intercom/intercom-ios`, `'Intercom'` (iOS manifest), `@intercom/intercom-react-native`, `intercom_flutter` |
| Zendesk | request | Reviews | support ticket themes next to review themes | `zendesk.messaging`, `com.zendesk:`, `zendesk/sdk_messaging_ios`, `ZendeskSDKMessaging`, `zendesk_messaging` |
| Helpshift | request | Reviews | in-app support ticket themes | `com.helpshift`, `HelpshiftX`, `helpshift-sdk-ios`, `helpshift_flutter` |

### Found by files in the repo

| Tool | Status | Screen | What Nalya does with it | Sign |
|---|---|---|---|---|
| Xcode Cloud | connect | Releases | build status, through the App Store Connect key Nalya already has | a `ci_scripts` folder next to the Xcode project |
| Expo EAS | request | Releases | builds and submissions | `eas.json` |
| Bitrise | connect | Releases | build status | `bitrise.yml` or `bitrise.yaml` |
| Codemagic | connect | Releases | build status | `codemagic.yml` or `codemagic.yaml` |
| Crowdin | connect | ASO | listing translations through the team's translation memory | `crowdin.yml` or `crowdin.yaml` |
| Lokalise | connect | ASO | listing translations through the team's translation memory | `lokalise.yml`, `.lokalise.yml`, or a GitHub workflow that uses a `lokalise/` action |
| Phrase | connect | ASO | listing translations through the team's translation memory | `.phrase.yml` or `.phraseapp.yml` |
| Claude Code | connect | Issues | Nalya hands it a crash or review finding and follows the fix PR to release | a `.claude` folder, a Claude Code project instructions file at the root, or a GitHub workflow that uses `anthropics/claude-code-action` |
| GitHub Copilot | connect | Issues | Nalya files the finding as an issue for it and follows the PR | `.github/copilot-instructions.md` or a Copilot workflow under `.github/workflows` |
| Cursor (background runs) | connect | Issues | Nalya hands it a finding and follows the PR | `.cursorrules` or a `.cursor` folder with rules |
| OpenAI Codex | request | Issues | Nalya hands it a finding and follows the PR | a `.codex` folder |

Claude Code, GitHub Copilot, Cursor and Codex are the AI coding tools group:
suggest the one the repo shows, and if several, list them once.
