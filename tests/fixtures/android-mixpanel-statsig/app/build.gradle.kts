plugins {
    id("com.android.application")
    kotlin("android")
    id("com.google.gms.google-services")
    id("com.google.firebase.crashlytics")
}

android { namespace = "com.example.shop" }

dependencies {
    implementation(libs.mixpanel)
    implementation(libs.statsig)
    implementation(platform("com.google.firebase:firebase-bom:33.5.1"))
    implementation("com.google.firebase:firebase-crashlytics")
    implementation("com.android.billingclient:billing-ktx:7.1.1")
}
