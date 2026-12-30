#!/usr/bin/env python3
"""Turn a checkout of a release tag into the Alexa build, using only files from this fork.

Usage: prepare.py <checkout of the tag> <tag> <our version>
"""
import pathlib
import re
import shutil
import sys

from sources import FORK, OFFICIAL_SITE, SITE, use_copies

src, tag, version = pathlib.Path(sys.argv[1]), *sys.argv[2:4]
root = pathlib.Path(__file__).parent.parent
upstream = "esphome/home-assistant-voice-pe"


def replace(text, old, new):
    if old not in text:
        raise SystemExit(f"::error::{old!r} not found. Upstream's layout has changed, so the scripts need a look")
    return text.replace(old, new)


base = src / "home-assistant-voice.yaml"
text = use_copies(base.read_text())
# Upstream loads its component and sounds from its dev branch. Use the tag in this fork.
text = replace(text, f"https://github.com/{upstream}/raw/dev/", f"https://github.com/{FORK}/raw/{tag}/")
text = replace(text, f"url: https://github.com/{upstream}\n      ref: dev\n", f"url: https://github.com/{FORK}\n      ref: \"{tag}\"\n")
base.write_text(text)

factory = src / "home-assistant-voice.factory.yaml"
text = factory.read_text()
# Every copy of the address must change: the Beta firmware switch sets it again at each boot.
text = replace(text, OFFICIAL_SITE, SITE)
text = replace(text, "version: dev", f'version: "{version}"')
factory.write_text(text)

allowed = (f"https://github.com/{FORK}/", f"https://github.com/{FORK}\n", f"{SITE}/", f"{SITE}\n")
for path in (base, factory):
    lines = [line for line in path.read_text().splitlines(keepends=True) if not line.lstrip().startswith("#")]
    for url in re.findall(r"(?:https?|github)://[^\s\"']+\n?", "".join(lines)):
        # The import address is removed by the Alexa YAML.
        if not url.startswith(allowed) and not url.startswith("github://"):
            raise SystemExit(f"::error::{path.name} still uses {url.strip()}")

shutil.copy(root / "alexa/home-assistant-voice.alexa.yaml", src)
shutil.copytree(root / "alexa/model", src / "alexa-model")
shutil.copytree(root / "upstream/files", src / "fork-files")
print(f"Prepared {version}")
