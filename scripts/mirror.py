#!/usr/bin/env python3
"""Record upstream's newest stable and beta releases and copy the outside files they need.

Usage: mirror.py <bare clone of upstream> <JSON file with upstream's releases>
"""
import json
import pathlib
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

from sources import copy_path, outside_files

clone, releases_file = sys.argv[1:3]
root = pathlib.Path(__file__).parent.parent / "upstream"


def fetch(url):
    path = root / "files" / copy_path(url)
    try:
        with urllib.request.urlopen(url, timeout=60) as response:
            data = response.read()
    except (urllib.error.URLError, TimeoutError) as error:
        if not path.exists():
            raise SystemExit(f"::error::Could not download {url}: {error}")
        print(f"::warning::Could not download {url}, keeping the copy we have: {error}")
        return path.read_bytes()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return data


def number(release):
    return tuple(map(int, release["tag_name"].split(".")))


releases = [
    r for r in json.loads(pathlib.Path(releases_file).read_text())
    if not r["draft"] and re.fullmatch(r"\d+\.\d+\.\d+", r["tag_name"])
]
newest = {
    "stable": max((r for r in releases if not r["prerelease"]), key=number),
    "beta": max(releases, key=number),  # a stable release newer than every beta counts too
}
for tag in sorted({r["tag_name"] for r in newest.values()}):
    yaml = subprocess.run(
        ["git", "-C", clone, "show", f"{tag}:home-assistant-voice.yaml"],
        check=True, capture_output=True, text=True,
    ).stdout
    for url in outside_files(yaml):
        data = fetch(url)
        if url.endswith(".json"):  # the manifest names its model file
            fetch(urllib.parse.urljoin(url, json.loads(data)["model"]))

root.mkdir(exist_ok=True)
channels = {c: {"tag": r["tag_name"], "notes": (r["body"] or "").strip()} for c, r in newest.items()}
(root / "channels.json").write_text(json.dumps(channels, indent=2) + "\n")
print(", ".join(f"{c}: {r['tag']}" for c, r in channels.items()))
