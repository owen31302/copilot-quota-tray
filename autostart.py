"""Login startup for an AppIndicator tray."""

import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile

from gi.repository import GLib, Gtk


def desktop_argument(value):
    # Escape special characters inside a quoted desktop Exec argument.
    escaped = value.replace("%", "%%")
    for character in ("\\", '"', "`", "$"):
        escaped = escaped.replace(character, "\\" + character)
    return '"' + escaped + '"'


def login_item(app_id, name, script, environment=()):
    config = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
    path = config / "autostart" / f"{app_id}.desktop"
    item = Gtk.CheckMenuItem(label="Start at login")
    item.set_active(path.is_file())

    def toggle(widget):
        try:
            if not widget.get_active():
                path.unlink(missing_ok=True)
                return
            variables = [f"{key}={os.environ[key]}" for key in environment if key in os.environ]
            command = [*variables, sys.executable, str(Path(script).resolve())]
            entry = GLib.KeyFile()
            entry.set_string("Desktop Entry", "Type", "Application")
            entry.set_string("Desktop Entry", "Name", name)
            # KeyFile escapes the backslashes when storing the value.
            entry.set_string("Desktop Entry", "Exec", "/usr/bin/env " + " ".join(map(desktop_argument, command)))
            entry.set_boolean("Desktop Entry", "Terminal", False)
            path.parent.mkdir(parents=True, exist_ok=True)
            with NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as temp:
                temporary = Path(temp.name)
                try:
                    temp.write(entry.to_data()[0])
                    temp.close()
                    temporary.replace(path)
                finally:
                    temporary.unlink(missing_ok=True)
        except (OSError, GLib.Error) as error:
            widget.handler_block(handler)
            widget.set_active(not widget.get_active())
            widget.handler_unblock(handler)
            dialog = Gtk.MessageDialog(
                message_type=Gtk.MessageType.ERROR, buttons=Gtk.ButtonsType.CLOSE,
                text="Could not change login startup",
            )
            dialog.format_secondary_text(str(error))
            dialog.connect("response", lambda window, _: window.destroy())
            dialog.show()

    handler = item.connect("toggled", toggle)
    return item
