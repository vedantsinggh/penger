# Around you

Small helpers that react when you come, go, travel or take a call. Each one reacts to something
Penger already notices (the phone's beacon, the lock screen, a call, a connection), so none of them
adds a polling loop, a background service or a wake lock. Laptop switches are in **Settings → Around
you** and on the command line; phone switches are on the **Around you** card in the phone app.

## Laptop left behind

You get up from a café table with your phone and walk off. Half a minute later the phone says
**Laptop left behind**.

- The laptop sends a small Bluetooth beacon of its own while it's awake. Like the phone's, it carries
  only a tag that changes every 30 seconds and that only your phone can recognise.
- The phone doesn't scan for it. It hands Android one background scan that runs in the Bluetooth chip
  and wakes Penger only when the beacon is first heard and when it disappears. Phones whose Bluetooth
  chip can't do that say so on the card, and the switch stays off.
- It stays quiet when the laptop is on a network you marked **Home** (`penger place home`, or
  **Settings → Places**). The laptop tells the phone which kind of place it's in; the phone needs no
  location for this.
- Closing the lid is fine: the laptop tells the phone it is going to sleep, so its beacon stopping
  doesn't count. (That message needs the phone to be connected at the time.)

Off by default. Switch it on in the phone app (that switches the laptop's beacon on too), in
**Settings → Around you**, or with `penger left-behind on`. The phone needs the **Nearby devices**
permission.
