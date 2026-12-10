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

## Walk and talk

A call comes in and you take it through the laptop. Halfway through you need to get up and fetch
something from the next room, so you just walk. Once the phone is clearly away from the laptop, the
call moves to the phone's earpiece. Sit down again and it comes back to the laptop.

- It needs call audio on the laptop: the phone paired with the laptop over Bluetooth (see
  `penger audio`), and **Calls on the laptop** on in the phone app so the laptop knows a call is on.
- "Away" is the same test auto-lock uses, so it takes about as long: usually half a minute to a
  minute after you leave, by which time you are out of the room. It doesn't happen while you are
  typing on the laptop, and a short dip in the signal doesn't count.
- The laptop simply lets go of the phone's hands-free connection, and Android moves the call to the
  earpiece by itself. Coming back, it reconnects hands-free and Android moves the call over.
- With **Bring the call back when I return** off, the call stays on the phone; hands-free is
  reconnected after the call, so the next call can be heard on the laptop again.

Nothing runs between calls. On by default. Laptop: **Settings → When you come and go**, or
`penger walk-talk on|off` and `penger walk-talk-return on|off`.
