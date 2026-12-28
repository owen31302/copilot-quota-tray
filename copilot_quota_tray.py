#!/usr/bin/python3
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import json
import math
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import webbrowser

import cairo
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("AyatanaAppIndicator3", "0.1")
from gi.repository import AyatanaAppIndicator3 as Indicator, GLib, Gtk

ROOT = Path(__file__).resolve().parent
LABELS = {"chat": "Chat", "premium_interactions": "Premium interactions"}
DASHBOARD = "https://github.com/settings/copilot/features"


def fetch():
    result = subprocess.run(
        [os.environ.get("COPILOT_QUOTA_NODE", "node"), ROOT / "quota.mjs"],
        cwd=ROOT, capture_output=True, text=True, timeout=30, check=True,
    )
    snapshots = json.loads(result.stdout)
    if not isinstance(snapshots, dict):
        raise ValueError("Invalid Copilot quota response")
    return {key: value for key, value in snapshots.items()
            if key != "completions" and isinstance(value, dict)
            and value.get("hasQuota") is not False}


def percentage(snapshot):
    value = snapshot.get("remainingPercentage")
    if (not snapshot.get("isUnlimitedEntitlement") and type(value) in (int, float)
            and math.isfinite(value) and 0 <= value <= 100):
        return value
    return None


def describe(key, snapshot, *, menu=False):
    label = LABELS.get(key, key.replace("_", " ").capitalize())
    prefix = "" if menu and key == "chat" else f"{label}: "
    remaining = percentage(snapshot)
    if snapshot.get("isUnlimitedEntitlement"):
        line = f"{prefix}Unlimited"
    elif remaining is None:
        line = f"{prefix}Remaining unknown"
    else:
        line = f"{prefix}{remaining:g}% left"
    used = snapshot.get("usedRequests")
    total = snapshot.get("entitlementRequests")
    if type(used) in (int, float) and type(total) in (int, float) and total > 0:
        line += f" · {used:g} / {total:g} used"
    reset = snapshot.get("resetDate")
    if isinstance(reset, str):
        try:
            date = datetime.fromisoformat(reset.replace("Z", "+00:00"))
            if date.tzinfo:
                date = date.astimezone()
            separator = "\n" if menu else " · "
            line += separator + date.strftime("Resets %b %d, %H:%M %Z").rstrip()
        except ValueError:
            pass
    return line


def draw_ring(path, remaining, *, unlimited=False):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, 64, 64)
    context = cairo.Context(surface)
    context.set_line_width(9)
    context.set_line_cap(cairo.LINE_CAP_ROUND)
    context.set_source_rgba(0.55, 0.60, 0.65, 0.8)
    context.arc(32, 32, 23, 0, math.tau)
    context.stroke()
    if remaining is not None:
        color = ((1, 0.30, 0.31) if remaining <= 15 else
                 (0.98, 0.75, 0.14) if remaining <= 35 else (0.29, 0.87, 0.50))
        context.set_source_rgb(*color)
        start = -math.pi / 2
        if remaining:
            context.arc(32, 32, 23, start, start + math.tau * remaining / 100)
            context.stroke()

        label = "∞" if unlimited else f"{remaining:.0f}"
        context.select_font_face("sans-serif", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        context.set_font_size(30 if len(label) <= 2 else 22)
        bounds = context.text_extents(label)
        context.move_to(
            32 - bounds.x_bearing - bounds.width / 2,
            32 - bounds.y_bearing - bounds.height / 2,
        )
        context.set_source_rgb(1, 1, 1)
        context.show_text(label)
    surface.write_to_png(str(path))


class Tray:
    def __init__(self, icon_dir):
        self.icon_dir = Path(icon_dir)
        self.icons = ("quota-a.png", "quota-b.png")
        self.icon_index = 0
        self.snapshots = {}
        self.updated = None
        self.status = "Loading Copilot quota…"
        self.pending = False
        self.executor = ThreadPoolExecutor(max_workers=1)
        self.indicator = Indicator.Indicator.new(
            "copilot-quota-tray", "dialog-question", Indicator.IndicatorCategory.APPLICATION_STATUS
        )
        self.render()
        self.indicator.set_status(Indicator.IndicatorStatus.ACTIVE)
        GLib.timeout_add_seconds(300, self.refresh)
        self.refresh()

    def render(self):
        meters = [value for snapshot in self.snapshots.values()
                  if (value := percentage(snapshot)) is not None]
        remaining = min(meters, default=None)
        unlimited = remaining is None and any(
            snapshot.get("isUnlimitedEntitlement") for snapshot in self.snapshots.values()
        )
        if unlimited:
            remaining = 100
        icon = self.icon_dir / self.icons[self.icon_index]
        draw_ring(icon, remaining if not self.status else None, unlimited=unlimited)
        self.indicator.set_icon_full(str(icon), "GitHub Copilot quota")
        self.icon_index ^= 1

        menu = Gtk.Menu()
        lines = [self.status] if self.status else []
        for key, snapshot in self.snapshots.items():
            lines.extend(describe(key, snapshot, menu=True).splitlines())
        for line in lines:
            item = Gtk.MenuItem(label=line)
            item.set_sensitive(False)
            menu.append(item)
        menu.append(Gtk.SeparatorMenuItem())
        refresh_label = "Refresh now"
        if self.updated:
            refresh_label += self.updated.strftime(" · Last successful %H:%M:%S")
        for label, action in [
            (refresh_label, self.refresh),
            ("Open Copilot settings", lambda: webbrowser.open(DASHBOARD)),
            ("Quit", Gtk.main_quit),
        ]:
            item = Gtk.MenuItem(label=label)
            item.connect("activate", lambda _, callback=action: callback())
            menu.append(item)
        menu.show_all()
        self.indicator.set_menu(menu)

    def refresh(self):
        if not self.pending:
            self.pending = True
            self.executor.submit(fetch).add_done_callback(
                lambda future: GLib.idle_add(self.complete, future)
            )
        return GLib.SOURCE_CONTINUE

    def complete(self, future):
        self.pending = False
        try:
            self.snapshots = future.result()
            self.updated = datetime.now().astimezone()
            self.status = "" if self.snapshots else "No Copilot quotas reported"
        except (OSError, ValueError, subprocess.SubprocessError):
            self.status = "Refresh failed · check Copilot login and connection"
        self.render()
        return GLib.SOURCE_REMOVE


def main():
    parser = argparse.ArgumentParser(description="GitHub Copilot quota indicator")
    parser.add_argument("--once", action="store_true", help="Print quota and exit")
    if parser.parse_args().once:
        try:
            lines = [describe(key, snapshot) for key, snapshot in fetch().items()]
        except (OSError, ValueError, subprocess.SubprocessError):
            parser.exit(1, "Could not read Copilot quota. Check Node.js, npm ci, Copilot login and connection.\n")
        print("\n".join(lines) if lines else "No Copilot quotas reported")
        return
    if not Gtk.init_check()[0]:
        parser.exit(1, "GTK could not connect to a desktop session.\n")
    with TemporaryDirectory(prefix="copilot-quota-tray-") as icons:
        tray = Tray(icons)
        try:
            Gtk.main()
        finally:
            tray.executor.shutdown(wait=True)


if __name__ == "__main__":
    main()
