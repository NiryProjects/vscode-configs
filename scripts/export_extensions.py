#!/usr/bin/env python3
import json, os, shutil, subprocess, sys
APPS = ["code", "cursor", "windsurf"]
def which_first(names):
    for n in names:
        p = shutil.which(n)
        if p: return n
    return None
def run(cmd):
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.STDOUT)
        return out.decode().splitlines()
    except Exception:
        return []
def main():
    app = which_first(APPS)
    if not app:
        print("No supported CLI found (code/cursor/windsurf). Ensure it’s on PATH."); sys.exit(1)
    exts = [e.strip() for e in run([app, "--list-extensions"]) if e.strip()]
    if not exts:
        print(f"No extensions returned by `{app} --list-extensions`."); sys.exit(2)
    os.makedirs(".vscode", exist_ok=True)
    with open(".vscode/extensions.json","w",encoding="utf-8") as f:
        json.dump({"recommendations": exts}, f, indent=2)
    print(f"Wrote {len(exts)} recommendations to .vscode/extensions.json using `{app}`")
if __name__ == "__main__": main()
