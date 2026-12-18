package com.gaddar.app

import android.app.Activity
import android.content.ActivityNotFoundException
import android.content.Intent
import android.graphics.Typeface
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.util.TypedValue
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.view.WindowInsets
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import android.widget.Toast

/*
 * Follow Gaddar (the Follow tab): Gaddar's own channels (Branding). A tap
 * opens one in its app or the browser. A TV may have no browser, so there
 * the address is shown in full under each name, and a tap that finds
 * nothing to open it with says the address.
 */
class FollowActivity : Activity() {
    override fun attachBaseContext(base: android.content.Context) = super.attachBaseContext(Lang.wrap(base))

    data class Link(val name: String, val handle: String, val url: String)

    companion object {
        val CHANNELS = listOf(
            Link("Telegram", Branding.TELEGRAM_HANDLE, Branding.TELEGRAM_URL),
        )
    }

    private fun dp(v: Float) = TypedValue.applyDimension(TypedValue.COMPLEX_UNIT_DIP, v, resources.displayMetrics).toInt()

    private fun label(size: Float, color: Int, bold: Boolean = false) = TextView(this).apply {
        setTextSize(TypedValue.COMPLEX_UNIT_SP, size)
        setTextColor(getColor(color))
        if (bold) setTypeface(typeface, Typeface.BOLD)
        textAlignment = View.TEXT_ALIGNMENT_VIEW_START
    }

    private val swipe by lazy { Chrome.Swipe(this, { Chrome.Tab.FOLLOW }) { Chrome.go(this, it) } }

    override fun dispatchTouchEvent(ev: android.view.MotionEvent): Boolean {
        swipe.feed(ev)
        return super.dispatchTouchEvent(ev)
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        Accent.apply(this)
        super.onCreate(savedInstanceState)
        val tv = Tv.isTv(this)
        val root = Column(this, null).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(dp(16f), dp(16f), dp(16f), dp(16f))
        }
        root.addView(label(20f, R.color.text, true).apply { setText(R.string.followTitle) })
        root.addView(label(13f, R.color.text_dim).apply { setText(R.string.followDesc); setPadding(0, dp(4f), 0, dp(8f)) })
        if (tv) root.addView(label(13f, R.color.text_dim).apply { text = getString(R.string.followTelegram) + ": " + Branding.TELEGRAM_URL.removePrefix("https://"); setPadding(0, 0, 0, dp(8f)) })
        group(root, getString(R.string.followChannels), CHANNELS, tv)

        val scroll = ScrollView(this).apply {
            id = View.generateViewId()
            addView(root, android.widget.FrameLayout.LayoutParams(android.widget.FrameLayout.LayoutParams.MATCH_PARENT, android.widget.FrameLayout.LayoutParams.WRAP_CONTENT, Gravity.CENTER_HORIZONTAL))
            setBackgroundColor(getColor(R.color.bg))
            defaultFocusHighlightEnabled = false
        }
        val frame = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setBackgroundColor(getColor(R.color.bg)) }
        frame.addView(Chrome.header(this).first)
        frame.addView(scroll, LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, 0, 1f))
        frame.addView(Chrome.bottomBar(this, Chrome.Tab.FOLLOW) { Chrome.go(this, it) })
        setContentView(frame)
        Tv.rings(window)
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
            if (Build.VERSION.SDK_INT < Build.VERSION_CODES.VANILLA_ICE_CREAM) {
                @Suppress("DEPRECATION")
                window.setDecorFitsSystemWindows(false)
            }
            frame.setOnApplyWindowInsetsListener { v, insets ->
                val bars = insets.getInsets(WindowInsets.Type.systemBars() or WindowInsets.Type.displayCutout())
                v.setPadding(bars.left, bars.top, bars.right, bars.bottom)
                insets
            }
        }
    }

    private fun group(root: LinearLayout, title: String, links: List<Link>, tv: Boolean) {
        root.addView(label(12f, R.color.text_faint, true).apply { text = title; setPadding(0, dp(12f), 0, dp(4f)) })
        val perRow = if (tv) 1 else 2
        var line: LinearLayout? = null
        for ((i, l) in links.withIndex()) {
            if (i % perRow == 0) {
                line = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
                root.addView(line, LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT).apply { topMargin = dp(8f) })
            }
            val row = LinearLayout(this).apply {
                orientation = LinearLayout.VERTICAL
                gravity = Gravity.CENTER_VERTICAL
                setPadding(dp(12f), dp(10f), dp(12f), dp(10f))
                isFocusable = true
                isClickable = true
                setBackgroundResource(R.drawable.card)
                contentDescription = "${l.name} ${l.handle}"
                setOnClickListener { open(l) }
            }
            row.addView(label(14f, R.color.text).apply { text = l.name; maxLines = 1 })
            row.addView(label(12f, R.color.text_faint).apply {
                text = if (tv) l.url.removePrefix("https://") else l.handle
                textDirection = View.TEXT_DIRECTION_LTR
                maxLines = 1
            })
            line!!.addView(row, LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f).apply {
                if (i % perRow == 1) marginStart = dp(8f)
            })
        }
        if (perRow == 2 && links.size % 2 == 1) line?.addView(View(this), LinearLayout.LayoutParams(0, 1, 1f).apply { marginStart = dp(8f) })
    }

    private fun open(l: Link) {
        try {
            startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(l.url)).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
        } catch (_: ActivityNotFoundException) {
            Toast.makeText(this, l.url.removePrefix("https://"), Toast.LENGTH_LONG).show()
        } catch (_: Exception) {
            Toast.makeText(this, l.url.removePrefix("https://"), Toast.LENGTH_LONG).show()
        }
    }
}
