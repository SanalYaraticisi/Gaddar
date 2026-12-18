package com.gaddar.app

// HTTPS (443). Alan adı ve / ile başlayan yolu ayrı girin. Boş alanlar servisi kapatır.
internal object Endpoints {
    const val ONLINE_HOST = ""
    const val ONLINE_PING = "/v1/ping"
    const val ONLINE_LEAVE = "/v1/leave"
    const val REPORT_HOST = ""
    const val REPORT_PATH = ""
    const val PRIVACY = ""
    const val CONFIG_HOST = ""
    const val CONFIG_PATH = ""
    const val CONFIG_KEY = ""

    // GitHub deposu "sahip/depo" biçiminde (güncelleme, reklam listesi, mağaza ve
    // rehber bağlantıları için). Boş bırakılırsa bu uzak kontroller kapalıdır.
    val REPO: String = BuildConfig.REPO
    val REPO_URL: String get() = if (REPO.isBlank()) "" else "https://github.com/$REPO"
}
