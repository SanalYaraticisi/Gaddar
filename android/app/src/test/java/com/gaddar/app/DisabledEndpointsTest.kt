package com.gaddar.app

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test
import java.io.File

/* With Endpoints left blank nothing reaches out: no repository links, no
 * guide link, no stores or ad list refresh, no notice links to GitHub. */
class DisabledEndpointsTest {
    // The old brand's words, spelled backwards so the rebrand sweep
    // (scripts/gaddar-rebrand.py) leaves this file alone.
    private val OLD_BRAND = Regex(listOf("ylduorhs", "erahsedoc", "pyxtumu").joinToString("|") { it.reversed() }, RegexOption.IGNORE_CASE)
    @Test
    fun noRepositoryLinksWhenBlank() {
        assumeTrue(Endpoints.REPO.isBlank())
        assertEquals("", Endpoints.REPO_URL)
        assertEquals("", UpdateCheck.REPO_URL)
        assertEquals("", UpdateCheck.RELEASES_URL)
        assertEquals("", NationalNet.guideUrl("tr"))
        assertEquals("", NationalNet.guideUrl("xx"))
        assertNull(RemoteConfig.noticeLink("https://github.com/someone/Gaddar/releases/latest"))
    }

    @Test
    fun noAdListRefreshWhenBlank() {
        assumeTrue(Endpoints.REPO.isBlank())
        val f = File.createTempFile("adb", ".txt").apply { deleteOnExit() }
        // The file-level rule alone would say "due" (empty list)...
        assertTrue(AdBlock.due(f, System.currentTimeMillis()))
        // ...but the source key is the blank repository's.
        assertEquals("raw.githubusercontent.com//site-list/adblock.txt", AdBlock.SOURCE_KEY)
    }

    @Test
    fun noForeignApkIsPicked() {
        assumeTrue(Endpoints.REPO.isBlank())
        assertNull(Versions.apkUrl(listOf("Gaddar-2.6.0-Android.apk" to "https://github.com/someone/Gaddar/releases/download/v2.6.0/Gaddar-2.6.0-Android.apk")))
        assertNull(Versions.apkUrl(listOf("Gaddar-2.6.0-Android.apk" to "https://evil.example/Gaddar-2.6.0-Android.apk")))
    }

    @Test
    fun brandIsGaddarEverywhere() {
        val root = generateSequence(File(".").absoluteFile) { it.parentFile }.first { File(it, "android/app/src/main/res/values/strings.xml").exists() }
        val res = File(root, "android/app/src/main/res")
        val offenders = res.walkTopDown().filter { it.isFile && (it.extension == "xml" || it.extension == "txt") }
            .filter { f -> f.readLines().any { l -> !l.contains("Copyright (c) 2026") && OLD_BRAND.containsMatchIn(l) } }
            .map { it.relativeTo(res).path }.toList()
        assertTrue(offenders.toString(), offenders.isEmpty())
        assertFalse(OLD_BRAND.containsMatchIn(File(root, "android/app/src/main/res/values/strings.xml").readText()))
    }
}
