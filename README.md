# GitHub Copilot Quota Tray

Track GitHub Copilot account quotas in the Pop!_OS COSMIC system tray.

The Copilot badge identifies the tray icon. The ring displays the lowest
remaining percentage across reported limited quotas as a rounded whole number. Green means above 35%, amber means above 15% through 35%, and red means
15% or lower. A gray ring indicates unavailable data or a failed refresh. The
menu shows each reported quota with used and included quantities and a
local-time reset when GitHub supplies those values.

![Branded Copilot quota tray on COSMIC showing Chat at 41.9% remaining](docs/copilot-branded-menu.png)

The green Copilot ring rounds 41.9% remaining to 42. The menu shows the exact value and reset time.

## Setup

Install the system packages on Pop!_OS or Ubuntu if needed:

```sh
sudo apt install python3-gi python3-cairo gir1.2-gtk-3.0 gir1.2-ayatanaappindicator3-0.1
```

Use Node.js 20.19+ on the 20.x line, or 22.12+. Run these commands from the project
directory:

```sh
npm ci
/usr/bin/python3 copilot_quota_tray.py --once
/usr/bin/python3 copilot_quota_tray.py
```

The SDK's bundled runtime uses the active Copilot account. If you need to sign
in, run the GitHub Copilot CLI and use `/login`. If your desktop launcher does
not inherit the terminal's Node.js path, set `COPILOT_QUOTA_NODE` to the
absolute path of your Node.js executable.

## Refresh behavior

The tray fetches a snapshot at launch, every five minutes, and on **Refresh
now**. On a failed refresh, the last successful values remain visible with
Code completions are excluded. Unsupported quota categories are omitted,
and reset times are shown only for categories that return them.

Quota data comes from the [Copilot SDK account quota RPC](https://docs.github.com/en/copilot/how-tos/copilot-sdk/features/usage-and-billing).
The app reads the account quota without submitting a model prompt.

The Copilot badge is from [GitHub Primer Octicons](https://github.com/primer/octicons/blob/main/icons/copilot-24.svg). See the included [MIT license](OCTICONS-LICENSE).
