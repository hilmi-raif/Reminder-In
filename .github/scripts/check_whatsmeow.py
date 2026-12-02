import json
import os
import re
import subprocess
from urllib.request import urlopen


MODULE = "go.mau.fi/whatsmeow"
VERSION = re.compile(
    r"v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)"
    r"(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?"
    r"(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?"
)


def version_key(version):
    match = VERSION.fullmatch(version)
    if not match:
        raise ValueError(f"Invalid Go module version: {version!r}")

    major, minor, patch, prerelease = match.groups()
    identifiers = []
    for item in prerelease.split(".") if prerelease else ():
        if item.isdigit():
            if len(item) > 1 and item.startswith("0"):
                raise ValueError(f"Invalid Go module version: {version!r}")
            identifiers.append((0, int(item)))
        else:
            identifiers.append((1, item))
    return int(major), int(minor), int(patch), prerelease is None, identifiers


def check(pinned, candidate):
    current, latest = version_key(pinned), version_key(candidate)
    if latest > current:
        return "update available"
    if latest < current:
        return "pinned version is newer"
    return "up to date"


def write_candidate(pinned, candidate, output):
    if check(pinned, candidate) == "update available":
        print(f"candidate={candidate}", file=output)


def main():
    mod = json.loads(subprocess.check_output(["go", "mod", "edit", "-json"]))
    pinned = next((dep["Version"] for dep in mod.get("Require") or [] if dep["Path"] == MODULE), None)
    if pinned is None:
        raise SystemExit(f"{MODULE} is not pinned in go.mod")

    with urlopen(f"https://proxy.golang.org/{MODULE}/@latest", timeout=20) as response:
        candidate = json.load(response)["Version"]

    result = f"{MODULE}: pinned `{pinned}`, candidate `{candidate}` — {check(pinned, candidate)}"
    print(result)
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as output:
            print(result, file=output)
    if output_path := os.environ.get("GITHUB_OUTPUT"):
        with open(output_path, "a", encoding="utf-8") as output:
            write_candidate(pinned, candidate, output)


if __name__ == "__main__":
    main()
