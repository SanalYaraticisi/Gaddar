package com.gaddar.app

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

/* Gaddar's own channel and logo survive every upstream merge
 * (scripts/gaddar-rebrand.py, branding/). */
class BrandingTest {
    private val res = File("src/main/res")

    @Test
    fun telegramChannelIsNamed() {
        assertEquals("https://t.me/SanalBest", Branding.TELEGRAM_URL)
        assertEquals(1, FollowActivity.CHANNELS.size)
        assertEquals(Branding.TELEGRAM_URL, FollowActivity.CHANNELS[0].url)
    }

    @Test
    fun followTabIsShown() {
        val chrome = File("src/main/java/com/gaddar/app/Chrome.kt").readText()
        assertTrue(chrome.contains("Tab.values().filter { it != Tab.LOGS }"))
    }

    @Test
    fun aboutPageLinksTheChannel() {
        val layout = File(res, "layout/activity_main.xml").readText()
        assertTrue(layout.contains("@+id/telegramRow"))
        assertTrue(File("src/main/java/com/gaddar/app/MainActivity.kt").readText().contains("R.id.telegramRow"))
    }

    @Test
    fun launcherUsesTheGaddarLogo() {
        val icon = File(res, "mipmap-anydpi/ic_launcher.xml").readText()
        assertTrue(icon.contains("@mipmap/ic_launcher_foreground"))
        for (d in listOf("mdpi", "hdpi", "xhdpi", "xxhdpi", "xxxhdpi"))
            assertTrue(File(res, "mipmap-$d/ic_launcher_foreground.png").length() > 1000)
        assertTrue(File("../../branding/logo-master.png").exists())
    }
}
