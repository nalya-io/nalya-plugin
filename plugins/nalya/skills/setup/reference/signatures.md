# Finding the tools an app uses

Search with Grep and Glob from the app's root. Skip `node_modules`, `build`,
`.gradle`, `Pods`, `DerivedData`, `.build`, `.dart_tool`, `Carthage`,
`.expo`, `vendor` and `dist`.

## Files to search

- **Manifests**: `build.gradle`, `build.gradle.kts`, `settings.gradle(.kts)`,
  `gradle/libs.versions.toml`, `Podfile`, `Podfile.lock`, `Package.swift`,
  `Package.resolved`, `*.xcodeproj/project.pbxproj`, `Cartfile(.resolved)`,
  `package.json`, `pubspec.yaml`, `app.json`, `app.config.(js|ts)`.
- **Code**: `*.kt`, `*.kts`, `*.java`, `*.swift`, `*.m`, `*.mm`, `*.ts`,
  `*.tsx`, `*.js`, `*.jsx`, `*.dart`, `*.cs`.

A version catalog (`libs.versions.toml`) can spell a library as
`group = "com.posthog", name = "posthog-android"`, so also search catalogs for
the group alone (the part before the colon).

## Platforms

| Platform | Sign |
|---|---|
| Kotlin Multiplatform | `kotlin("multiplatform")`, `org.jetbrains.kotlin.multiplatform` or `kotlinMultiplatform` in a Gradle file or catalog |
| Android | `com.android.application`, `androidApplication` or `android.application` in a Gradle file |
| iOS | a `project.pbxproj` or a `Podfile` |
| React Native / Expo | `react-native` / `expo` in `package.json` dependencies |
| Flutter | `sdk: flutter` in `pubspec.yaml` |
| Unity | `ProjectSettings/ProjectVersion.txt` |

No platform found means you're not at the app's root: find it first.

## SDKs (search manifests)

Each row is one module of a tool, the jobs that module can serve, and a
pattern for Grep. A tool counts only if the app also starts it in code.

| Tool | Module | Jobs | Pattern |
|---|---|---|---|
| PostHog | posthog | events, identity, errors, flags, experiments | `com\.posthog(\.android)?:posthog\|posthog-android\|PostHog/posthog-ios\|posthog-ios\|posthog-react-native\|posthog_flutter\|pod ['"]PostHog['"]` |
| Amplitude | analytics | events, identity | `com\.amplitude:(analytics-android\|android-sdk)\|['"]Amplitude(Swift)?['"]\|amplitude/Amplitude-(Swift\|iOS)\|@amplitude/analytics-react-native\|@amplitude/react-native\|amplitude_flutter` |
| Amplitude | experiment | flags, experiments | `com\.amplitude:experiment-android-client\|['"]AmplitudeExperiment['"]\|amplitude/experiment-ios-client\|@amplitude/experiment-react-native-client\|amplitude_experiment` |
| Mixpanel | mixpanel | events, identity, flags, experiments | `com\.mixpanel\.android:mixpanel-android\|['"]Mixpanel(-swift)?['"]\|mixpanel/mixpanel-(swift\|iphone)\|mixpanel-react-native\|mixpanel_flutter` |
| Statsig | statsig | flags, experiments | `com\.statsig:android-(sdk\|local-eval)\|pod ['"]Statsig['"]\|statsig-io/statsig-kit\|statsig-io/ios-sdk\|@statsig/(react-native\|expo)-bindings\|statsig-react-native` |
| Firebase | analytics | events | `firebase-analytics\|['"]FirebaseAnalytics['"]\|Firebase/Analytics\|productName = FirebaseAnalytics\|@react-native-firebase/analytics\|firebase_analytics` |
| Firebase | remote-config | flags | `firebase-config\|['"]FirebaseRemoteConfig['"]\|Firebase/RemoteConfig\|productName = FirebaseRemoteConfig\|@react-native-firebase/remote-config\|firebase_remote_config` |
| Crashlytics | crashlytics | errors | `firebase-crashlytics\|com\.google\.firebase\.crashlytics\|['"]FirebaseCrashlytics['"]\|Firebase/Crashlytics\|@react-native-firebase/crashlytics\|firebase_crashlytics` |
| Segment (router) | segment | events, identity | `com\.segment\.analytics\.(kotlin\|android)\|segmentio/analytics-(swift\|ios)\|pod ['"](Segment\|Analytics)['"]\|@segment/analytics-react-native\|segment_analytics` |
| mParticle (router) | mparticle | events, identity | `com\.mparticle:android-core\|mParticle-Apple-SDK\|mparticle-apple-sdk\|react-native-mparticle\|mparticle_flutter_sdk` |
| AppMetrica | appmetrica | events, errors, identity | `io\.appmetrica\.analytics:analytics\|com\.yandex\.android:mobmetricalib\|AppMetricaAnalytics\|YandexMobileMetrica\|appmetrica-sdk-ios\|@appmetrica/react-native-analytics\|appmetrica_plugin` |
| Sentry | sentry | errors | `io\.sentry:sentry-android\|io\.sentry\.android\.gradle\|pod ['"]Sentry['"]\|getsentry/sentry-cocoa\|@sentry/react-native\|sentry_flutter` |
| LaunchDarkly | launchdarkly | flags, experiments | `com\.launchdarkly:launchdarkly-android-client-sdk\|pod ['"]LaunchDarkly['"]\|launchdarkly/ios-client-sdk\|launchdarkly-react-native-client-sdk\|@launchdarkly/react-native-client-sdk\|launchdarkly_flutter_client_sdk` |
| Nalya SDK | sdk | errors | `io\.nalya:nalya(-android)?\|nalya-io/nalya-swift\|tapet-app/nalya-swift\|io\.verqu:verqu-android`; in code, `import io.nalya.sdk` or `import NalyaSDK` |

In the table, `\|` is a plain `|` in the pattern you pass to Grep.

**Through a router**: when Segment or mParticle is there, these mean events
reach a tool without its own SDK (count them for events and identity):
Amplitude `analytics-kotlin-amplitude|destinations:amplitude|analytics-swift-amplitude|plugin-amplitude-session|android-amplitude-kit|mParticle-Amplitude`,
Mixpanel `analytics-kotlin-mixpanel|destinations:mixpanel|analytics-swift-mixpanel|plugin-mixpanel|android-mixpanel-kit|mParticle-Mixpanel`,
Firebase (events only) `analytics-kotlin-firebase|destinations:firebase|analytics-swift-firebase|plugin-firebase|android-(google-analytics-)?firebase(-ga4)?-kit|mParticle-Google-Analytics-Firebase`,
AppMetrica `android-appmetrica-kit|mParticle-AppMetrica`.
Otherwise ask which destinations the router forwards to.

## Use in code (search code, only for tools found above)

These show a tool is really used for flags or experiments, or which tool
knows who the signed-in user is (the buyer ref for identity).

| Tool | Flags / experiments | Identity |
|---|---|---|
| PostHog | `isFeatureEnabled\|getFeatureFlag\|getFeatureFlagPayload\|useFeatureFlag\|reloadFeatureFlags` | `(PostHog\|posthog)\S*\.identify\(` |
| Amplitude | `Experiment(Client)?\b.*\b(fetch\|variant)\(\|\.variant\(\s*['"]` | `(amplitude\|Amplitude)\S*\.(setUserId\|userId\s*=)` |
| Mixpanel | `(getVariant\|isEnabled\|loadFlags\|areFlagsReady)\(\|\.flags\.` | `(mixpanel\|Mixpanel)\S*\.identify\(` |
| Statsig | `(checkGate\|getFeatureGate\|useGate\|getExperiment\|useExperiment\|getDynamicConfig)\(` | `Statsig\S*\.(updateUser\|initialize)\(` |
| Firebase | `(remoteConfig\|RemoteConfig\|FirebaseRemoteConfig)\b.*\b(fetchAndActivate\|getBoolean\|getString\|configValue)` | `setUserId\(` |
| Segment | | `(analytics\|Analytics)\S*\.identify\(` |
| mParticle | | `(MParticle\|mParticle)\S*\.(identity\|Identity)\b` |
| AppMetrica | | `(AppMetrica\|YandexMetrica\|YMMYandexMetrica)\S*\.setUserProfileI[Dd]` |
| LaunchDarkly | `(boolVariation\|stringVariation\|jsonVariation\|variation)\(` | |

PostHog and Mixpanel count for flags and experiments only when the code reads
a flag from them.

## Working out each job

For each job (events, errors, flags, experiments, identity), the candidates
are the tools found whose module serves it. Look up in `providers.md` whether
Nalya can read that job from each one (live, coming, partial or no). Then:

- **one** readable candidate: that tool;
- **several**: the owner picks (prefer the one the code uses for the job);
- **not-readable**: candidates exist but Nalya can't read any;
- **none**: no candidate.

**errors** is different: Issues merges every source Nalya can read, and the
Nalya SDK reports crashes itself.

**Connect** is every tool Nalya can read at least one job from.

**Binding**: without a binding, Nalya serves a job from the first connected
tool in the order PostHog, Amplitude, Mixpanel, Statsig, Firebase, Segment,
mParticle, AppMetrica that can do it. A job needs a binding when that first
tool isn't the one chosen for it, or when the owner has to pick between
several.

## Which Nalya SDK fits

- React Native, Expo, Flutter or Unity: no Nalya SDK yet (planned). Nalya
  still reads the connected tools, and subscriptions still arrive from the
  stores' server notifications.
- Kotlin Multiplatform: `io.nalya:nalya`, in `commonMain`, for Android and iOS.
- Android: `io.nalya:nalya-android` (Maven Central).
- iOS: the NalyaSDK Swift package, `https://github.com/nalya-io/nalya-swift`.
