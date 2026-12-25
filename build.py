#!/usr/bin/env python3
"""Packages Yap Dictation for Flow Launcher into Yap.Dictation-<version>.zip."""

import hashlib
import json
import os
import shutil
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent

manifest = json.loads((HERE / "plugin.json").read_text(encoding="utf-8"))
version = manifest["Version"]
zip_name = f"Yap.Dictation-{version}.zip"
zip_path = HERE / zip_name

# Ensure Images/app.png exists (mirror from siyuan/icon.png if missing).
images_dir = HERE / "Images"
images_dir.mkdir(exist_ok=True)
icon_dest = images_dir / "app.png"
if not icon_dest.exists():
    shutil.copyfile(ROOT / "siyuan" / "icon.png", icon_dest)

files = [
    "plugin.json",
    "SettingsTemplate.yaml",
    "main.py",
    "plugin/yap_history.py",
    "Images/app.png",
    "README.md",
    "LICENSE",
]

for rel in files:
    src = HERE / rel
    if not src.is_file():
        raise FileNotFoundError(f"Missing required Flow Launcher file: {rel}")
    if rel.endswith((".py", ".json", ".md", ".yaml")):
        txt = src.read_text(encoding="utf-8")
        if "\u2014" in txt:
            raise ValueError(f"Em-dash found in {rel}")

if zip_path.exists():
    zip_path.unlink()

with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
    for rel in files:
        zf.write(HERE / rel, arcname=rel)

data = zip_path.read_bytes()
sha256 = hashlib.sha256(data).hexdigest()

public_plugins = ROOT / "apps" / "app" / "public" / "plugins"
if public_plugins.is_dir():
    shutil.copyfile(zip_path, public_plugins / f"yap-flow-launcher-{version}.zip")

print(f"Built {zip_name} ({len(data):,} bytes, sha256={sha256})")
