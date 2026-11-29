#!/usr/bin/env python3
"""Install the W6 recipe into an already-working scoped extension project."""

import argparse
import importlib.util
import json
from pathlib import Path
import shutil

from shipping_task_limit import Stand, project_readers
import verify

EXAMPLE = verify.ROOT / "examples/review-uiux-extensions"


def check(binary):
    spec = importlib.util.spec_from_file_location("w6_install", EXAMPLE / "install.py")
    installer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(installer)
    stand = Stand(binary, "aif-classic")
    backup = None
    try:
        project_readers(stand)
        overlay = stand.folder / "extend.yaml"
        original = installer.load(overlay.read_text())
        assert original["authoring"] == "prifly-extension/5"
        assert {entry["point"] for entry in original["extensions"]} == {"before-verify", "before-review"}
        before, _ = verify.compile_package(binary, stand.authority, stand.repo, stand.package, stand.root / "before")
        plan, changes = installer.plan(stand.repo, stand.package, EXAMPLE / "configurations/review.json",
                                       "review", "review", "commit", "abandoned", "done", "implementation")
        backup = installer.apply(stand.repo, plan, changes)
        updated = installer.load(overlay.read_text())
        assert updated["authoring"] == original["authoring"]
        assert updated["extensions"][:len(original["extensions"])] == original["extensions"]
        after, _ = verify.compile_package(binary, stand.authority, stand.repo, stand.package, stand.root / "after")
        assert before["build_key"] != after["build_key"]
        return {"authoring": updated["authoring"], "existing_points": 2, "w6_calls": 2}
    finally:
        if backup:
            shutil.rmtree(backup)
        stand.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(check(args.binary.resolve(strict=True))))
