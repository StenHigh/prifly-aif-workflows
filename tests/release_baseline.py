"""Select the nearest reachable stable release without comparing a tag to itself."""

from pathlib import Path
import re
import subprocess

STABLE_TAG = re.compile(r"v\d+\.\d+\.\d+")


def previous_release(repository: Path, *, include_head=False):
    def git(*arguments):
        return subprocess.run(
            ["git", "-C", str(repository), *arguments],
            check=True, capture_output=True, text=True, timeout=60,
        ).stdout.splitlines()

    at_head = set() if include_head else set(git("tag", "--points-at", "HEAD"))
    reachable = git("tag", "--merged", "HEAD")
    candidates = [tag for tag in reachable if STABLE_TAG.fullmatch(tag) and tag not in at_head]
    if not candidates:
        return None
    matches = [argument for tag in candidates for argument in ("--match", tag)]
    return git("describe", "--tags", "--abbrev=0", *matches, "HEAD")[0]
