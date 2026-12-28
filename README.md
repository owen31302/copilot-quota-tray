# GitHub Copilot Quota Tray

Track GitHub Copilot account quotas in the Pop!_OS COSMIC system tray.

![GitHub Copilot quota tray showing 41.9% remaining and the reset time](docs/copilot-branded-menu.png)

## Features

- The GitHub Copilot badge identifies the tray icon. The ring shows the lowest available remaining percentage, rounded to a whole number.
- Green means above 35% remaining, amber means above 15% through 35%, and red means 15% or less.
- The menu shows the exact remaining percentage, usage totals, and a local reset time when available. Code completions are excluded.

## Requirements

- Python 3.10 or later.
- GTK 3, AyatanaAppIndicator3, and pycairo.
- Node.js 20.19 or later in the Node.js 20 series, or Node.js 22.12 or later.
- An active GitHub Copilot account. To sign in, open the Copilot CLI and run `/login`.

## Installation

Install the system packages on Pop!_OS or Ubuntu:

```sh
sudo apt install python3-gi python3-cairo gir1.2-gtk-3.0 gir1.2-ayatanaappindicator3-0.1
```

Download and extract **Source code (tar.gz)** from the [latest release](https://github.com/owen31302/copilot-quota-tray/releases/latest). Open a terminal in the extracted directory.

Install the Copilot SDK:

```sh
npm ci
```

## Usage

From the project directory, start the tray:

```sh
/usr/bin/python3 copilot_quota_tray.py
```

Add `--once` to print the current quota and exit. If the tray cannot find Node.js, set `COPILOT_QUOTA_NODE` to the absolute path of your Node.js executable.

### Start at login

Open the tray icon menu and check **Start at login** to launch the tray
automatically when you sign in to Pop!_OS COSMIC. Uncheck it to turn off
automatic startup. The tray stays open for your current session.

## Development version

Clone the repository if you want to test unreleased changes or contribute:

```sh
git clone https://github.com/owen31302/copilot-quota-tray.git
cd copilot-quota-tray
npm ci
```

## Refresh behavior

The tray reads quota via the [Copilot SDK account quota RPC](https://docs.github.com/en/copilot/how-tos/copilot-sdk/features/usage-and-billing) at launch and every five minutes. Select **Refresh now** for an immediate update. The same row shows the last successful refresh time.

If a refresh fails, the tray shows a gray ring and the menu keeps the last successful values alongside the error. The quota lookup does not submit a model prompt.

The Copilot badge is from [GitHub Primer Octicons](https://github.com/primer/octicons/blob/main/icons/copilot-24.svg) under the included [MIT license](OCTICONS-LICENSE).
