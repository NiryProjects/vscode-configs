#!/usr/bin/env python3
import argparse
import json
import os
import platform
import shutil
import sys
from pathlib import Path

LOC = {
    "darwin": {
        "code": "~/Library/Application Support/Code/User",
        "cursor": "~/Library/Application Support/Cursor/User",
        "windsurf": "~/Library/Application Support/Windsurf/User",
    },
    "linux": {
        "code": "~/.config/Code/User",
        "cursor": "~/.config/Cursor/User",
        "windsurf": "~/.config/Windsurf/User",
    },
    "windows": {
        "code": r"%APPDATA%\Code\User",
        "cursor": r"%APPDATA%\Cursor\User",
        "windsurf": r"%APPDATA%\Windsurf\User",
    },
}
APPS_ORDER = ["code", "cursor", "windsurf"]


def expand(p: str) -> Path:
    return Path(os.path.expandvars(os.path.expanduser(p)))


def detect_base(app_hint: str | None):
    sysname = platform.system().lower()
    root = (
        "darwin"
        if "darwin" in sysname or "mac" in sysname
        else "linux"
        if "linux" in sysname
        else "windows"
    )
    table = LOC[root]
    if app_hint:
        return expand(table[app_hint]), app_hint
    for a in APPS_ORDER:
        path = expand(table[a])
        if path.exists():
            return path, a
    return expand(table[APPS_ORDER[0]]), APPS_ORDER[0]


def copy_file(src: Path, dst: Path, merge_settings: bool):
    if not src.exists():
        print(f"Skip (not found): {src}")
        return False
    if merge_settings and dst.exists():
        try:
            with open(src, "r", encoding="utf-8") as f:
                sdata = json.load(f)
            with open(dst, "r", encoding="utf-8") as f:
                ddata = json.load(f)
            if isinstance(sdata, dict) and isinstance(ddata, dict):
                merged = {**sdata, **ddata}
                with open(dst, "w", encoding="utf-8") as f:
                    json.dump(merged, f, indent=2)
                print(f"Merged settings into {dst}")
                return True
        except Exception:
            pass
    import shutil as sh

    sh.copy2(src, dst)
    print(f"Copied {src} -> {dst}")
    return True


def main():
    ap = argparse.ArgumentParser(
        description="Export user settings/keybindings into .vscode/"
    )
    ap.add_argument(
        "--app", choices=APPS_ORDER, help="Force app (code/cursor/windsurf)"
    )
    ap.add_argument(
        "--merge", action="store_true", help="Merge into existing .vscode/settings.json"
    )
    args = ap.parse_args()
    user_dir, app_used = detect_base(args.app)
    settings_src = user_dir / "settings.json"
    keys_src = user_dir / "keybindings.json"
    out_dir = Path(".vscode")
    out_dir.mkdir(exist_ok=True)
    settings_dst = out_dir / "settings.json"
    keys_dst = out_dir / "keybindings.json"
    print(f"Using {app_used} user dir: {user_dir}")
    ok1 = copy_file(settings_src, settings_dst, merge_settings=args.merge)
    ok2 = copy_file(keys_src, keys_dst, merge_settings=False)
    if not (ok1 or ok2):
        print(
            "Nothing exported. Make sure you have user settings/keybindings in the detected app."
        )
        sys.exit(2)


if __name__ == "__main__":
    main()
