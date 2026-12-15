# Adding the Nalya SDK

Prefer the Nalya MCP tool `install_sdk` (pass the app and platform): it returns
the app's own ingest key and the current snippets. Use this page when the
Nalya MCP server isn't connected; put a clearly marked placeholder where the
ingest key goes and tell the owner where to find it (the app's App SDK page
in Nalya).

The **ingest key** (`lo_pub_…`) is public: it only lets a build append events
for one app, and it is meant to ship in the binary. Put it where the app keeps
its other client SDK keys (a Gradle property feeding `BuildConfig`, an
`.xcconfig` or `Info.plist` entry, a config object), following the app's own
convention. If the app has none, inline it as below. Secret keys (the `vq_…`
MCP key, any vendor secret or service account) never go in the app.

Versions: Kotlin `io.nalya:nalya` / `io.nalya:nalya-android` **0.5.0** (Maven
Central). Swift package `NalyaSDK` **0.1.0** from
`https://github.com/nalya-io/nalya-swift`.

## Android (native)

```kotlin
// app/build.gradle.kts → dependencies (or the version catalog, if the app uses one)
implementation("io.nalya:nalya-android:0.5.0")
```

```kotlin
// Application.onCreate(), after the app's other SDKs are set up
import io.nalya.sdk.Nalya

Nalya.init(this, BuildConfig.NALYA_INGEST_KEY, buyerRef = null)
// then the buyer ref line for the identity tool (reference/providers.md)
```

```kotlin
// PurchasesUpdatedListener, for each purchase in the PURCHASED state
for (productId in purchase.products) {
    Nalya.trackPurchase(
        productId = productId,
        purchaseToken = purchase.purchaseToken,
        isSubscription = false, // true when the product is a subscription
    )
}
```

## Kotlin Multiplatform (Android + iOS)

```kotlin
// shared module → commonMain.dependencies
implementation("io.nalya:nalya:0.5.0")
```

```kotlin
// shared startup code
Nalya.init(ingestKey = "<NALYA_INGEST_KEY>", buyerRef = null)
```

Android keeps `Nalya.init(context, key, buyerRef)` if the app prefers it. On
iOS, report a verified StoreKit 2 purchase with
`Nalya.trackApplePurchase(productId = …, jws = verification.jwsRepresentation)`.

## iOS (Swift / SwiftUI)

Add the package `https://github.com/nalya-io/nalya-swift` (product
`NalyaSDK`) from 0.1.0: in `Package.swift`, or tell the developer to add it in
Xcode (File → Add Package Dependencies) when the project is managed by Xcode
alone. Don't hand-edit `project.pbxproj`.

```swift
import NalyaSDK

// At startup (App init or application(_:didFinishLaunchingWithOptions:))
Nalya.configure(ingestKey: "<NALYA_INGEST_KEY>")
```

```swift
let options: Set<Product.PurchaseOption> =
    Nalya.buyerRefUuid().map { [.appAccountToken($0)] } ?? []
let result = try await product.purchase(options: options)
if case .success(let verification) = result {
    Nalya.trackPurchase(verification)
}
// Also from the Transaction.updates listener.
```

## What the SDK does and doesn't do

- Reports one-time purchases as store proofs (never amounts) and crashes plus
  handled errors (`Nalya.recordError`) to Issues. Crash capture is on by
  default and chains to the app's other crash handlers; opt out with
  `captureCrashes = false` only if the owner asks.
- Subscriptions arrive server-side from Play and App Store notifications, so
  subscription calls are safe but skipped.
- It sends no usage events and doesn't replace or talk to the app's analytics tools.
- Every call is best-effort in the background; nothing throws.
