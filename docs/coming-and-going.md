# Coming and going

Penger already knows two things most tools don't: how near your phone is (its Bluetooth beacon) and
whether the laptop is locked. The features on this page react when those change. They need
**Tell the laptop when I'm close** on in the phone app and **Listen for my phone's Bluetooth
beacon** on in the laptop's Settings.

None of them adds a polling loop. The laptop already reads the beacon once a second for auto-lock,
and these features hear only when its state changes (near, mid, away). The lock screen is followed
through its D-Bus signal.

## Was that you?

You left the laptop locked and went for lunch with your phone. Someone types your password and
unlocks it. Your phone buzzes: "Your laptop was just unlocked. You're not near it. Was that you?"
with **Lock it now** and **It was me**.

- It asks when the laptop is unlocked while the phone has been **away for at least a minute**.
- It also tells you when a **wrong password** is typed on the lock screen while you're away (one
  notification a minute at most, with a count). The laptop reads this from your own system journal,
  and only while the screen is locked and the phone is away.
- **Lock it now** locks the laptop at once. It works for ten minutes, once per alert. The phone can't
  ask for anything else this way.
- It stays silent if the phone's beacon hasn't been near this laptop in the last 12 hours, so a phone
  with its beacon switched off doesn't raise an alarm every time you unlock.
- The phone must be able to reach the laptop (the same network) for the alert to arrive. If it's out
  of reach, the alert waits up to ten minutes for it.

The lock and unlock rules themselves don't change: this only watches.

On by default. Laptop: **Settings → When you come and go**, or `penger was-that-you on|off`.
