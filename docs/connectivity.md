# Connectivity: networks, Bluetooth and the hotspot request

## Which network Penger needs

The phone and the laptop must be on the **same local network**. Either of these works:

- both on the same Wi-Fi network, or
- the laptop connected to the phone's hotspot (the phone and the laptop are then on one network).

The phone finds the laptop through mDNS: the laptop announces `_penger._tcp` through Avahi, and the
phone looks for it with Android's `NsdManager` (`android/app/src/main/java/app/penger/Discovery.kt`).
mDNS only reaches devices on the same local network. There is no relay server, no account, and no
saved or manually entered address to fall back on. So when the two devices are on different
networks, they do not connect.

### What does not work

| Situation | Result |
|---|---|
| Different networks, or the phone on mobile data with no hotspot | No connection |
| Guest Wi-Fi or a network with client isolation | Usually no connection: such networks block mDNS and traffic between devices |
| A VPN such as Tailscale between the devices | No connection: mDNS does not cross the VPN, and an address cannot be entered by hand |

### What works without a shared network

These features use Bluetooth, not Wi-Fi:

- **Lock and unlock by distance.** The phone sends a Bluetooth LE beacon; the laptop measures how
  near it is.
- **The hotspot request** (below). The laptop sends a Bluetooth LE beacon of its own.
- **Call audio** through the laptop, after the phone is paired with the laptop over Bluetooth once.

Notes and to-do lists stay editable on both devices while they are apart. They sync as soon as the
phone connects again.

## The hotspot request

Penger cannot switch the phone's hotspot on by itself: Android does not let an ordinary app do that.
What it can do is remind you at the right moment. When the laptop loses internet and the phone is
close, the phone shows a notification. Tap it to open the hotspot switch, then switch the hotspot on.

### Set it up once

1. **On the phone:** in the Penger app, switch on **Hotspot for the laptop**. Allow the Bluetooth
   scan permission when Android asks for it.
2. **On the laptop:** run `penger hotspot on`, or in the app's Settings switch on **Ask my phone for
   a hotspot when I'm offline**. It is off by default.
3. **On the laptop:** connect to the phone's hotspot once by hand, so that NetworkManager saves it.
   From then on the laptop joins it by itself.

### What happens each time

1. The laptop loses internet. After about 3 seconds offline (`OFFLINE_AFTER` in
   `daemon/penger_hotspot.py`), it starts broadcasting its Bluetooth beacon.
2. If the phone is within a few metres, it recognises the beacon and shows a notification. It shows
   one at most every 5 minutes.
3. Tap the notification and switch on the hotspot.
4. The laptop asks NetworkManager to rescan Wi-Fi and joins the hotspot. The notification disappears
   when the laptop connects, and the laptop stops broadcasting once it is back online.

### Test it

Run `penger hotspot test`, or press **Test the hotspot request** in the app's Settings. The laptop
then behaves as if it were offline for one minute.

### Requirements

- Bluetooth on, on both devices.
- The laptop's network managed by NetworkManager: Penger reads `nmcli general` to tell whether the
  laptop is online. If it cannot ask NetworkManager, it assumes the laptop is online and broadcasts
  nothing.
- The phone scans for the beacon only while it is not connected to the laptop.

### Privacy

Nothing is broadcast while the laptop is online, and nothing at all unless you switched the feature
on. The beacon uses the same tagged format as the phone's proximity beacon: the tag is derived from
the pairing secret and changes every 30 seconds, so only your phone recognises it and a bystander
cannot follow it.
