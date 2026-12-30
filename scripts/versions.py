#!/usr/bin/env python3
"""Work out what to build and what to publish. Reads this fork's release names on stdin.

versions.py builds [--rebuild]   JSON list of the builds to make
versions.py publish              stable=... and beta=... lines
"""
import json
import pathlib
import re
import sys

channels = json.loads((pathlib.Path(__file__).parent.parent / "upstream/channels.json").read_text())
stable, beta = channels["stable"]["tag"], channels["beta"]["tag"]
ours = [m.groups() for m in map(re.compile(r"(\d+\.\d+\.\d+)-alexa\.(\d+)").fullmatch, sys.stdin.read().split()) if m]


def last_build(tag):
    return max((int(n) for t, n in ours if t == tag), default=0)


if sys.argv[1] == "builds":
    print(json.dumps([
        {"tag": tag, "version": f"{tag}-alexa.{last_build(tag) + 1}", "prerelease": tag != stable}
        for tag in dict.fromkeys([stable, beta])
        if "--rebuild" in sys.argv or not last_build(tag)
    ]))
else:
    if not last_build(stable):
        raise SystemExit(f"::error::There is no build of {stable} to publish")
    # If the beta didn't build, beta users get the stable version.
    print(f"stable={stable}-alexa.{last_build(stable)}")
    print(f"beta={beta if last_build(beta) else stable}-alexa.{last_build(beta) or last_build(stable)}")
