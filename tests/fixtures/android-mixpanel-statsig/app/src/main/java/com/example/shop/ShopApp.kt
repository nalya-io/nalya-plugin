package com.example.shop

import android.app.Application
import com.mixpanel.android.mpmetrics.MixpanelAPI
import com.statsig.androidsdk.Statsig
import com.statsig.androidsdk.StatsigUser

class ShopApp : Application() {
    lateinit var mixpanel: MixpanelAPI

    override fun onCreate() {
        super.onCreate()
        mixpanel = MixpanelAPI.getInstance(this, BuildConfig.MIXPANEL_TOKEN, true)
        Statsig.initializeAsync(this, BuildConfig.STATSIG_CLIENT_KEY, StatsigUser(null))
    }

    fun signedIn(uid: String) {
        mixpanel.identify(uid)
        Statsig.updateUserAsync(StatsigUser(uid))
    }

    fun showNewPaywall(): Boolean = Statsig.checkGate("new_paywall")
}
