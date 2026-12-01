import SwiftUI
import PostHog
import Experiment

@main
struct ShopApp: App {
    let experiment = Experiment.initialize(apiKey: Config.amplitudeDeploymentKey)

    init() {
        PostHogSDK.shared.setup(PostHogConfig(apiKey: Config.posthogKey))
    }

    func signedIn(_ uid: String) {
        PostHogSDK.shared.identify(uid)
        experiment.fetch(user: ExperimentUserBuilder().userId(uid).build(), completion: nil)
    }

    var newOnboarding: Bool { experiment.variant("new-onboarding").value == "on" }

    var body: some Scene { WindowGroup { Text("Shop") } }
}
