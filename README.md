<p align="center">
  <img src="docs/img/banner.png" alt="Penger: local-first Linux desktop companion connecting Android and Linux" width="100%">
</p>

<p align="center">
  <a href="LICENSE"><img alt="License" src="https://img.shields.io/badge/License-MIT-ffb4ab?labelColor=1a1110&style=flat"></a>
  <a href="#requirements"><img alt="Linux" src="https://img.shields.io/badge/Linux-GNOME%20%26%20KDE-ffb4ab?labelColor=1a1110&style=flat&logo=linux&logoColor=white"></a>
  <a href="#requirements"><img alt="Android" src="https://img.shields.io/badge/Android-10%2B-ffb4ab?labelColor=1a1110&style=flat&logo=android&logoColor=white"></a>
</p>

<p align="center">
  <img src="docs/img/demo.gif" alt="Replying to a message from the laptop" width="560"><br>
  <sub>Replying to a message from the laptop. The reply is sent directly from your phone.</sub>
</p>

# Penger

**Penger** is a lightweight, local-first Linux desktop companion connecting Android and Linux with smart notifications, local AI assistance, and an animated penguin interface.

Like Apple's Continuity between a Mac and an iPhone, Penger bridges your Linux PC and Android phone with peer-to-peer simplicity: no accounts, no cloud servers, and no data leaving your local network.

---

## Long-Term Vision

The vision for Penger is to become a charming, intelligent, and unobtrusive desktop companion for Linux users:

- 🐧 **Animated Desktop Penguin:** A lightweight, pixel-art penguin floating on the Linux desktop that reacts to phone events, system notifications, and interactions.
- 📱 **Seamless Phone Integration:** A robust Android-to-Linux communication backbone.
- 🧠 **Local-First AI Assistance:** Powered by local models running via [Ollama](https://ollama.com/), ensuring zero private data ever touches external servers.
- 🔔 **Intelligent Notification Summaries:** On-device AI digests and groups noisy smartphone notifications into actionable desktop insights.
- 🔑 **Local OTP Detection & Smart Clipboard:** Automated detection of one-time login passcodes from incoming SMS and notifications with configurable desktop clipboard injection.
- 🎙️ **Push-to-Talk Desktop Voice:** Local voice commands and transcription powered by fast local speech recognition models.
- 🖥️ **Full Desktop Support:** First-class compatibility with both **GNOME** and **KDE Plasma** across Wayland and X11.

> [!NOTE]
> **Implementation Status:** The core Android-to-Linux integration infrastructure, dual desktop backend (GNOME & KDE Plasma), system tray, and CLI are fully implemented and operational today. The animated penguin desktop UI, Ollama AI integration, and local speech recognition are part of the active development roadmap and not yet implemented in this release.

---

## Current Features (What Works Today)

<table>
  <tr>
    <td width="50%" valign="middle"><img src="docs/img/tile-reply.png" alt="The reply window on the laptop"></td>
    <td width="50%" valign="middle">
      <h3>Reply from your keyboard</h3>
      <p>Phone notifications appear on the laptop with the app icon, the sender's avatar, and quick action buttons.</p>
      <p><b>Reply</b> opens a native dialog, sending the text reply back through the phone. Dismissing a notification on the phone dismisses it on Linux as well. Tested with WhatsApp, Signal, and Google Messages.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="middle"><img src="docs/img/tile-files.png" alt="Accepting a file transfer"></td>
    <td width="50%" valign="middle">
      <h3>File transfer with consent</h3>
      <p>Share photos, videos, or documents bidirectionally. Right-click any file in <b>Dolphin</b> or <b>Nautilus</b> and choose <b>Send to Phone</b>, or use the phone's Share sheet.</p>
      <p>Incoming transfers display <b>Accept</b> or <b>Decline</b> prompts before saving. Transfers achieve 45–55 MB/s over a 5 GHz local Wi-Fi / hotspot link.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="middle"><img src="docs/img/tile-phone.png" alt="Penger Android app"></td>
    <td width="50%" valign="middle">
      <h3>Native Android Companion</h3>
      <p>Share web links to open immediately in your default Linux browser. Text copied on the laptop syncs to Android, and tapping <b>Send Clipboard</b> sends it back.</p>
      <p><code>penger ring</code> triggers an alarm on the phone at full volume, even when set to silent.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="middle"><img src="docs/img/tile-settings.png" alt="Settings and diagnostics window"></td>
    <td width="50%" valign="middle">
      <h3>Proximity Lock & Hardware Unlock</h3>
      <p>The phone broadcasts an authenticated Bluetooth LE beacon that changes every 30 seconds. When you walk out of range, your Linux session locks automatically without interrupting active typing.</p>
      <p>When you return, the laptop unlocks using a hardware-backed cryptographic challenge signed inside the phone's secure keystore. A locked phone cannot unlock the PC.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="middle"><img src="docs/img/tile-sms.png" alt="The SMS window on Linux"></td>
    <td width="50%" valign="middle">
      <h3>SMS on the Desktop</h3>
      <p>Open the <b>Texts</b> page of the Penger app (<code>penger sms</code>) to read and reply to plain SMS conversations, with contact names fetched on demand from the phone.</p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="middle"><img src="docs/img/tile-qs.png" alt="Quick Settings tile"></td>
    <td width="50%" valign="middle">
      <h3>Quick Settings & Hotspot Nudge</h3>
      <p>Toggle the link at any time from Android's Quick Settings tile. When the laptop loses internet while the phone is near, Android offers a one-tap hotspot prompt.</p>
    </td>
  </tr>
</table>

---

## Architecture

Penger operates on a purely local, peer-to-peer architecture:

```text
Android Device (app.penger)                                        Linux Desktop (Penger Daemon)
┌─────────────────────────────────────────┐                        ┌─────────────────────────────────────────┐
│ • Background ListenerService            │  <=== pinned TLS ===>  │ • HTTPS Server (localhost / LAN)        │
│ • Notification Mirroring & Actions      │   (HTTP/1.1 + SSE)     │ • CLI Tool (`penger`)                   │
│ • Bi-directional File Transfers         │                        │ • Desktop Abstraction Layer:            │
│ • Telephony & SMS Bridge                │                        │     - GNOME (GSConnect / Mutter)        │
│ • Secure Keystore Unlock Key            │                        │     - KDE Plasma (Klipper / KScreen)    │
├─────────────────────────────────────────┤                        ├─────────────────────────────────────────┤
│ • Rotating BLE Beacon                   │  ... Bluetooth LE ...> │ • BlueZ BLE Proximity Scanner           │
│   HMAC-SHA256 beacon tag                │                        │ • Distance & Inactivity Tracker         │
├─────────────────────────────────────────┤                        ├─────────────────────────────────────────┤
│ • StrongBox / Keystore Signing          │  <-- challenge/resp -- │ • Hardware-backed Session Unlocker      │
│   ECDSA P-256 / Ed25519                 │                        │   logind / KScreenLocker DBus           │
└─────────────────────────────────────────┘                        └─────────────────────────────────────────┘
                                                                                        │
                                                                   [Planned: Penger Companion UI]
                                                                   ┌─────────────────────────────────────────┐
                                                                   │ • Floating Pixel-Art Penguin Sprite     │
                                                                   │ • Local Ollama LLM Inference Bridge     │
                                                                   │ • Smart Notification Summarizer         │
                                                                   │ • Local Push-to-Talk Speech Engine      │
                                                                   └─────────────────────────────────────────┘
```

### Components

1. **Linux Daemon (`daemon/penger_daemon.py`):**
   A lightweight Python daemon serving an HTTPS API and Server-Sent Events (SSE) stream. Pushes notifications, links, and clipboard data to the phone, handles file uploads, and coordinates proximity scanning.
2. **Desktop Abstraction Layer (`daemon/desktop/`):**
   Automatically detects whether the host session is **KDE Plasma** or **GNOME** (Wayland or X11) and provides native clipboard access (KDE Klipper D-Bus or GNOME GSConnect bridge), screen locking (KScreenLocker or Mutter ScreenSaver), session unlocking (`loginctl`), and file manager context menus.
3. **Command-Line Interface (`bin/penger`):**
   Full-featured CLI supporting all desktop actions, queries, settings, and diagnostics.
4. **Android Client (`android/`):**
   A native Kotlin / Jetpack Compose application (`app.penger`) targeting Android 10+. Features foreground connection maintenance, Quick Settings tile control, notification listener, camera-less QR pairing, and hardware keystore signature verification.
5. **System Tray (`daemon/penger_tray.py`):**
   StatusNotifierItem (SNI) system tray indicator showing connection status, quick clipboard triggers, and direct access to pairing and settings.

---

## Desktop Support and Compatibility Matrix

| Feature | GNOME (Wayland / X11) | KDE Plasma (Wayland) | KDE Plasma (X11) |
|---|---|---|---|
| **Local HTTPS & SSE Sync** | Full | Full | Full |
| **Notifications & Replies** | Full (`org.freedesktop.Notifications`) | Full (`org.freedesktop.Notifications`) | Full (`org.freedesktop.Notifications`) |
| **Shared Clipboard** | Full (via GSConnect extension) | Full (native via Klipper D-Bus) | Full (native via Klipper D-Bus) |
| **Proximity Auto-Lock** | Full (Mutter Idle + ScreenSaver) | Full (Distance + ScreenSaver lock) | Full (ScreenSaver / xprintidle) |
| **Phone Unlock** | Full (`loginctl unlock-session`) | Full (KScreenLocker logind signal) | Full (KScreenLocker logind signal) |
| **File Manager Context Menu** | Nautilus (GNOME Files) | Dolphin (KIO ServiceMenu) | Dolphin (KIO ServiceMenu) |
| **Call Controls & Bluetooth Audio** | Full (`bluetoothctl` + `pactl`) | Full (`bluetoothctl` + `pactl`) | Full (`bluetoothctl` + `pactl`) |
| **Offline Hotspot Nudge** | Full (`nmcli` + BlueZ) | Full (`nmcli` + BlueZ) | Full (`nmcli` + BlueZ) |
| **System Tray Indicator** | Optional (`penger tray` via AppIndicator) | Optional (`penger tray` via native SNI) | Optional (`penger tray` via native SNI) |

---

## Installation and Setup

### 1. Requirements

- **Linux PC:** GNOME or KDE Plasma (Wayland or X11). Requires Python 3, PyGObject, `python3-cryptography` (for unlock), OpenSSL, Avahi, BlueZ, and `libnotify-bin`.
- **Android Phone:** Android 10 or newer (tested up to Android 16).
- **Network:** Both devices must be on the same local Wi-Fi network, or the PC connected to the phone's personal hotspot.

### 2. PC Setup

Install dependencies:

```bash
# Debian / Ubuntu (GNOME or KDE Plasma)
sudo apt install python3-gi python3-cryptography gir1.2-adw-1 gir1.2-gtk-4.0 \
                 openssl avahi-daemon libnotify-bin xdg-utils

# Fedora
sudo dnf install python3-gobject python3-cryptography libadwaita gtk4 \
                 openssl avahi libnotify xdg-utils

# Arch Linux
sudo pacman -S python-gobject python-cryptography libadwaita gtk4 \
               openssl avahi libnotify xdg-utils
```

Clone the repository and run the installer:

```bash
git clone https://github.com/vedantsinggh/penger.git penger
cd penger
./install.sh
```

`install.sh` runs completely in user space without `sudo`:
- Automatically detects GNOME or KDE Plasma.
- Installs the `penger` command.
- Sets up `penger.service`, which starts with your desktop session.
- Keeps pairing tokens, certificates, and settings in `~/.config/penger`.
- Registers file manager integrations (**Send to Phone** in Dolphin and Nautilus).

> **Clipboard setup on GNOME:** Install and enable the [GSConnect](https://extensions.gnome.org/extension/1319/gsconnect/) extension (v74+ on GNOME 50). No device pairing with GSConnect is needed; Penger communicates via its local clipboard bridge.  
> **Clipboard setup on KDE Plasma:** Works out of the box with Plasma's native Klipper service; no extensions required.

### 3. Android App Setup

Building requires JDK 17+ and the Android SDK (API level 34+). Enable USB debugging on your phone:

```bash
cd android
./gradlew assembleDebug
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

### 4. Pairing

Start the pairing dialog:

```bash
penger pair
```

1. A window opens displaying a secure QR code.
2. In the Penger Android app, tap **Scan QR code** and point the camera at your screen.
3. Tap **Test connection** in the app to verify.
4. If your camera is unavailable, copy the textual code from the terminal and paste it directly into the app.

> [!CAUTION]
> The pairing code contains the shared secret token for your laptop. Never share or stream this code publicly.

---

## Command-Line Usage

All features are available from the `penger` command:

| Command | Description |
|---|---|
| `penger pair` | Display pairing QR code and token for phone registration. |
| `penger send <link or text>` | Push text or a URL to the phone (or send current clipboard if omitted). |
| `penger pull` | Request the phone's current clipboard text. |
| `penger sync [on\|off]` | Toggle or query automatic bidirectional clipboard sync. |
| `penger send-file <path>...` | Transfer files to the phone (prompts on phone before download). |
| `penger confirm [on\|off]` | Require confirmation before accepting incoming files on PC (default: on). |
| `penger app [page]` | Open the Penger app: `texts`, `notifications`, `notes`, `files`, `clipboard`, `calls`, `settings` or `pair`. |
| `penger settings` | Open the app's Settings page. |
| `penger forget` | Unpair: the paired phone is refused until it pairs again. |
| `penger tray` | Launch lightweight StatusNotifierItem system tray indicator. |
| `penger ring [stop]` | Sound an alarm on the phone at full volume (find my phone). |
| `penger sms` | Open the app's Texts page. |
| `penger call <number>` | Dial a phone number from the phone. |
| `penger answer` / `decline` / `hangup` | Control incoming and active phone calls from the laptop. |
| `penger audio [connect]` | Connect Bluetooth Hands-Free Profile (HFP) for call audio. |
| `penger autolock [on\|off]` | Toggle automatic screen locking when the phone is out of range. |
| `penger unlock [on\|off\|forget\|status]` | Configure cryptographic hardware unlock from the phone. |
| `penger hotspot [on\|off\|test]` | Trigger one-tap hotspot notification when PC loses internet. |
| `penger presence` | Display real-time Bluetooth beacon signal strength and distance. |

---

## Security & Privacy Model

Penger maintains strict local-first security guarantees:

- **Pinned TLS & Bearer Authentication:** Every local connection uses TLS with a self-signed certificate generated at install time. The phone pins the SHA-256 fingerprint during pairing, and requests require a high-entropy bearer token.
- **Strictly Local Network:** No servers, no accounts, and no analytics. Data travels directly over local Wi-Fi or hotspot connections.
- **Explicit File Consent:** Incoming transfers require user approval before saving. Files are written to temporary paths with sanitized filenames and verified against size quotas.
- **Ephemeral Proximity Beacon:** The Bluetooth LE beacon rotates every 30 seconds using HMAC-SHA256, contains no identifying information or MAC address leakage, and cannot be tracked by third parties.
- **Hardware-Backed Unlock:** Unlocking requires proximity, an active desktop session, an unlocked phone, and an ECDSA/Ed25519 signature generated in the phone's hardware Keystore / StrongBox.

---

## Roadmap

### 1. Phone Integration
- [x] Bidirectional link and text sharing.
- [x] Bidirectional file transfer with per-device confirmation prompts.
- [x] Push notification mirroring with inline keyboard replies and action buttons.
- [x] Bluetooth LE proximity detection and automatic session locking.
- [x] Cryptographic hardware-backed session unlock.
- [x] Desktop SMS conversation viewer and sender.
- [x] Phone call control (ringing notifications, answer, decline, dialer).
- [x] Offline hotspot nudge notification.
- [x] Android Quick Settings toggle tile.
- [x] Find my phone alarm.

### 2. Penger Implemented Features
- [x] Unified desktop abstraction layer (`daemon/desktop/`).
- [x] Full KDE Plasma support (Wayland and X11) with native Klipper clipboard integration.
- [x] Dolphin file manager integration via KIO ServiceMenu.
- [x] Native StatusNotifierItem (SNI) system tray indicator (`penger tray`).
- [x] systemd user service that starts with the desktop session (`penger.service`).
- [x] Comprehensive test suite covering desktop detection, KDE/GNOME backends, and installer.

### 3. Planned Penger Features
- [ ] **Animated Desktop Companion:** Lightweight floating pixel-art penguin companion on the desktop reacting to phone events.
- [ ] **Local AI with Ollama:** Seamless bridge to local Ollama LLMs for private, on-device query answering.
- [ ] **Smart Notification Summaries:** On-device clustering and bullet-point summaries of notification batches.
- [ ] **Automated OTP Detection:** Instant detection and one-tap clipboard copy of incoming verification codes.
- [ ] **Push-to-Talk Voice Interaction:** Local voice transcription and companion commands.

### 4. Future Enhancements
- [ ] Packaging: Signed Android APK releases, F-Droid inclusion, Flatpak / `.deb` / Arch PKGBUILD.
- [ ] Folder transfer support.
- [ ] Multi-device pairing (multiple phones or tablets).
- [ ] Media player remote controls (MPRIS bridge).

---

## Contributing and Development

Contributions, bug reports, and suggestions are welcome!

```text
bin/           CLI entry point (penger)
daemon/        Python background service, desktop abstractions, GTK4/Adwaita windows
  desktop/     Desktop environment backends (GNOME, KDE Plasma, generic)
android/       Kotlin / Jetpack Compose Android companion application
integrations/  Desktop entry files, Dolphin service menus, and Nautilus scripts
tests/         Unit test suite covering desktop detection, backends, and installer
```

### Running Tests
```bash
python3 -m unittest discover -s tests -v
```

### Running Service from Source
```bash
python3 -I daemon/penger_daemon.py serve
```

---

## License & Attribution

- **Penger** is licensed under the [MIT License](LICENSE).
- Forked from [ecoz](https://github.com/dakshhpanchal/ecoz) by **Daksh Panchal** (MIT).

Special thanks to the [GSConnect](https://github.com/GSConnect/gnome-shell-extension-gsconnect), [KDE Connect](https://kdeconnect.kde.org/), and [LocalSend](https://localsend.org/) communities for pioneering open-source device connectivity.
