#!/usr/bin/env python3
"""Check a finished build and get its files ready to publish.

Usage: check.py <build folder> <output folder> <tag> <our version>
"""
import hashlib
import json
import pathlib
import shutil
import sys

from sources import FORK, SITE

build, out = map(pathlib.Path, sys.argv[1:3])
tag, version = sys.argv[3:5]
root = pathlib.Path(__file__).parent.parent
manifest = json.loads((build / "manifest.json").read_text())
[entry] = manifest["builds"]
firmware = (build / entry["ota"]["path"]).read_bytes()

checks = {
    "contains the Alexa model": (root / "alexa/model/alexa.tflite").read_bytes() in firmware,
    "stable updates come from the fork": f"{SITE}/manifest.json".encode() in firmware,
    "beta updates come from the fork": f"{SITE}/manifest-beta.json".encode() in firmware,
    "no official update address": b"firmware.esphome.io" not in firmware,
    "no official repository address": b"esphome/home-assistant-voice-pe" not in firmware,
    "carries our version": version.encode() in firmware,
    "manifest has our version": manifest["version"] == version,
    "manifest checksum matches": entry["ota"]["md5"] == hashlib.md5(firmware).hexdigest(),
}
for name, ok in checks.items():
    print("ok  " if ok else "FAIL", name)
if not all(checks.values()):
    raise SystemExit("::error::The firmware failed its checks, so it is not published")

out.mkdir(parents=True)
for path in build.iterdir():
    if path.name.endswith((".ota.bin", ".factory.bin")):
        shutil.copy(path, out)
# The update site keeps each version in its own folder, so a cached manifest never mixes builds.
for part in (entry["ota"], *entry.get("parts", [])):
    part["path"] = f"{version}/{part['path']}"
channels = json.loads((root / "upstream/channels.json").read_text())
notes = next(c["notes"] for c in channels.values() if c["tag"] == tag)
notes = f"Voice PE {tag} with the Alexa wake word added.\n\n{notes}".strip()
entry["ota"]["summary"] = notes
entry["ota"]["release_url"] = f"https://github.com/{FORK}/releases/tag/{version}"
(out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
pathlib.Path("notes.md").write_text(notes + "\n")
