# The browser extension

One small extension for Firefox and the Chromium family (Chrome, Chromium, Brave, Edge, Vivaldi)
puts Penger in the browser:

- **Send tab to phone**: the page you're on opens on the phone with one tap on its notification.
- **Send all tabs**: every web page in the window arrives as one notification; **Open all** opens
  each in its own tab on the phone.
- **Right-click** a page, a link or selected text: **Send page / link / selection to phone**. A
  selected link opens on the phone; other text lands on the phone's clipboard.
- **From your phone**: the extension's popup lists the links you sent from the phone lately (the
  last 20, kept in memory until the service restarts), so a page you were reading on the phone is
  one click away.

## How it talks to Penger

The extension has no network permission at all. It talks to a small helper,
`integrations/browser/penger-browser-host`, through the browser's native messaging. The browser
starts the helper only when the extension sends something and stops it right after, so nothing
runs in the background. The helper passes each request to the Penger service on this laptop
(`https://127.0.0.1`, with the service's own token and certificate), and the service sends it to
the phone over the connection it already has. Only four requests get through: send a tab, send
tabs, send text, and list the phone's recent links.

## Install

1. Run `./install.sh` (again, if you installed Penger before this). It registers the helper with
   each browser it finds: it prints a `browsers:` line naming them. Install the browser first if it
   isn't listed, then run the installer again.
2. Load the extension from `integrations/browser/extension` in this checkout:

**Firefox** (121 or newer): open `about:debugging#/runtime/this-firefox`, click **Load Temporary
Add-on…** and pick `integrations/browser/extension/manifest.json`. Firefox forgets temporary add-ons
when it quits, so do this after each restart, or use Firefox Developer Edition or Nightly with
`xpinstall.signatures.required` set to `false` in `about:config` and install a zip of the folder for
good.

**Chrome, Chromium, Brave, Edge, Vivaldi**: open `chrome://extensions` (or `brave://extensions`,
`edge://extensions`), switch on **Developer mode**, click **Load unpacked** and pick the
`integrations/browser/extension` folder. It stays installed across restarts. Its ID is always
`biikekcckkfckhbcbdegjlplgfdhjbfn`, which is the one the helper allows.

Pin the Penger button to the toolbar for one-click sending.

## Limits

- Only web pages (`http` and `https`) are sent; `about:`, `chrome://`, `file://` and the like are
  skipped.
- Up to 50 tabs at a time.
- Browsers installed as a Snap or Flatpak run sandboxed and usually can't start the helper. Use the
  browser from your distribution's packages, or allow native messaging in the sandbox.
- If the phone isn't connected, what you send waits up to 10 minutes for it.
