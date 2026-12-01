import io.nalya.sdk.Nalya

fun startNalya() {
    Nalya.init("<NALYA_INGEST_KEY>", buyerRef = null)
}
