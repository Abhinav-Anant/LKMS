# Parent app and notifications

**Why:** reach parents without depending only on WhatsApp.

**Decided by Abhinav:** parents who get an app notification still get the same WhatsApp message.

## Approaches
1. **Installable web app with web push** (chosen). One codebase, no app store, works on Android and on iPhone 16.4+ once added to the home screen.
2. Android wrapper in the Play Store. Store account, review and a second release process; same web push underneath.
3. Native apps. A second codebase, far more work.

## Design
- Manifest and icons are served by Django from the school profile, so every school gets its own name, colour and logo.
- A service worker shows notifications and an offline page. It caches no school or child data.
- `push` app: `PushSubscription` (one per parent device) and `PushMessage` (queue). `core.notify` passes the rows
  WhatsApp queued to `push.service.queue`, so every parent message, present and future, reaches both.
  Sign-in codes are never pushed. A WhatsApp opt-out or WhatsApp being off does not stop app notifications.
- `send_push` worker delivers, honouring the quiet hours; dead subscriptions are deleted.
- The signing (VAPID) key is derived from `DJANGO_SECRET_KEY`: nothing new to configure.
- In the installed app a parent stays signed in (refresh token in localStorage). In a browser tab it is unchanged.

**Not included:** staff notifications, Hindi, an in-app message inbox.
