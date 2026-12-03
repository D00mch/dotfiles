#!/usr/bin/env python3
"""Restore the dotfiles MacShot preferences and open the installed app."""

import plistlib
import subprocess
import time
from pathlib import Path


BUNDLE = "com.sw33tlie.macshot.macshot"
PRESET = Path(__file__).resolve().parents[1] / ".config/macshot/settings.plist"
PREFERENCES = Path.home() / "Library/Containers" / BUNDLE / "Data/Library/Preferences" / f"{BUNDLE}.plist"


def macshot_app(action):
    return subprocess.check_output([
        "/usr/bin/osascript", "-l", "JavaScript", "-e",
        'ObjC.import("AppKit"); ' +
        f'const apps = $.NSRunningApplication.runningApplicationsWithBundleIdentifier("{BUNDLE}"); ' +
        action,
    ], text=True).strip()


def wait_for(condition, error):
    deadline = time.monotonic() + 15
    while not condition():
        if time.monotonic() >= deadline:
            raise SystemExit(error)
        time.sleep(0.2)


def restore_preferences(preset, preferences):
    domain = str(preferences.with_suffix(""))
    current = {}
    if preferences.exists():
        current = plistlib.loads(subprocess.check_output(["/usr/bin/defaults", "export", domain, "-"]))
    restored = current | preset
    if restored == current:
        return False
    subprocess.run(["/usr/bin/defaults", "import", domain, "-"],
                   input=plistlib.dumps(restored), check=True)
    return True


def main():
    settings = plistlib.loads(PRESET.read_bytes())
    launch = ["/usr/bin/open", "-g", "-b", BUNDLE]
    running = "apps.count > 0"
    was_running = macshot_app(running) == "true"

    # On a clean install, let macOS create the app's sandbox container first.
    if not PREFERENCES.parent.is_dir():
        if not was_running:
            subprocess.run(launch, check=True)
        wait_for(PREFERENCES.parent.is_dir, "MacShot did not initialize its preferences directory.")
        if not was_running:
            wait_for(lambda: macshot_app(running) == "true", "MacShot did not start.")
            macshot_app("if (apps.count) apps.firstObject.terminate;")
            wait_for(lambda: macshot_app(running) == "false", "MacShot did not exit after initializing.")

    changed = restore_preferences(settings, PREFERENCES)
    if not was_running:
        subprocess.run(launch, check=True)
    elif changed:
        print("MacShot preferences restored. Reopen MacShot to reload its shortcuts.")


if __name__ == "__main__":
    main()
