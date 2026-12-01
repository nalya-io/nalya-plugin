plugins {
    kotlin("multiplatform")
    id("com.android.application")
}
kotlin {
    sourceSets {
        commonMain.dependencies {
            implementation("io.nalya:nalya:0.4.0")
        }
        androidMain.dependencies {
            implementation("com.posthog:posthog-android:3.9.0")
        }
    }
}
