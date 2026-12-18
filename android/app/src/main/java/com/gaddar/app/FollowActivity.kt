package com.gaddar.app

/* No accounts to follow in this build: the screen closes at once. Kept so an
 * old shortcut or intent naming it still resolves. */
class FollowActivity : android.app.Activity() {
    override fun onCreate(savedInstanceState: android.os.Bundle?) {
        super.onCreate(savedInstanceState)
        finish()
    }
}
