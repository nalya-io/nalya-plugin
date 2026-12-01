package com.example.shop

import com.android.billingclient.api.Purchase
import com.android.billingclient.api.PurchasesUpdatedListener

val listener = PurchasesUpdatedListener { result, purchases ->
    purchases?.filter { it.purchaseState == Purchase.PurchaseState.PURCHASED }?.forEach { p ->
        // grant entitlement
    }
}
