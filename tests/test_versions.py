#!/usr/bin/env python3
"""Every published byte carries a version that moved with it, measured against the last release.

A consumer pins a component by `id@version` and a package by its version. Serving
different bytes under a version it already holds is invisible to it: the content
arrives, nothing says it changed.
"""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from release_baseline import previous_release

ROOT = Path(__file__).resolve().parents[1]
PACKAGES = ("aif-classic", "aif-fanout", "aif-fix", "aif-profiled", "aif-review-evidence", "aif-ui-ux", "aif-feature", "openclaw-test-audit")


def git(*arguments, ok=(0,)):
    result = subprocess.run(["git", "-C", str(ROOT), *arguments], capture_output=True, text=True)
    if result.returncode not in ok:
        raise AssertionError(f"git {' '.join(arguments)}: {result.stderr.strip()}")
    return result.stdout


def declared_version(source):
    for line in source.splitlines():
        if line.startswith("version: "):
            return line[len("version: ") :].strip()
    return None


def released_source(tag, path):
    result = subprocess.run(["git", "-C", str(ROOT), "show", f"{tag}:{path}"], capture_output=True, text=True)
    return result.stdout if result.returncode == 0 else None


class ReleasedVersionTest(unittest.TestCase):
    def setUp(self):
        # A local edit on a released checkout must move relative to that
        # release. A clean commit tagged by CI must move relative to its predecessor.
        dirty = bool(git("status", "--porcelain", "--", *PACKAGES).strip())
        self.tag = previous_release(ROOT, include_head=dirty)
        if not self.tag:
            self.skipTest("no preceding stable release tag is reachable")
        changed = set(git("diff", "--name-only", self.tag, "--", *PACKAGES).splitlines())
        changed.update(git("ls-files", "--others", "--exclude-standard", "--", *PACKAGES).splitlines())
        self.changed = sorted(changed)

    def test_a_changed_component_declares_a_new_version(self):
        for path in self.changed:
            if not path.endswith(".yaml"):
                continue
            released = released_source(self.tag, path)
            current = (ROOT / path).read_text() if (ROOT / path).is_file() else None
            if released is None or current is None:
                continue  # Added or removed: the package version below carries it.
            before, after = declared_version(released), declared_version(current)
            if before is None and after is None:
                continue  # Decision definitions are identified by their digest.
            self.assertNotEqual(before, after, f"{path} changed since {self.tag} while it still declares {before}")

    def test_a_source_context_moves_when_its_file_bytes_change(self):
        # Inline text used to move with the context YAML. A Markdown source can
        # now change on its own, while the same context version names new bytes.
        for package in PACKAGES:
            for path in sorted((ROOT / package / "contexts").glob("*.yaml")):
                text = path.read_text()
                source = next((line[len("source: "):].strip() for line in text.splitlines()
                               if line.startswith("source: .prifly/workflows/")), None)
                if source is None:
                    continue
                source_path = source.removeprefix(".prifly/workflows/")
                source_file = ROOT / source_path
                self.assertTrue(source_file.is_file(), f"{path} names missing {source_path}")
                before = subprocess.run(["git", "-C", str(ROOT), "show", f"{self.tag}:{source_path}"],
                                        capture_output=True)
                if before.returncode == 0 and before.stdout == source_file.read_bytes():
                    continue
                relative = str(path.relative_to(ROOT))
                released = released_source(self.tag, relative)
                if released is not None:
                    self.assertNotEqual(declared_version(released), declared_version(text),
                                        f"{relative} still declares {declared_version(text)} "
                                        f"but its source {source_path} changed since {self.tag}")

    def test_a_referencing_component_follows_the_one_it_names(self):
        # A step is sealed with the bytes of what it references, so bumping a
        # bridge and leaving the step alone makes the step's version name two
        # different documents. Authorities on prifly-project-profile/2 key their
        # inventory on exactly that version and refuse the second one.
        # A placeholder names a file of its own package: aif-profiled's
        # `{{context_aif-implement-bridge}}` is not aif-classic's, so what moved
        # is kept per package.
        moved = {package: set() for package in PACKAGES}
        for path in self.changed:
            if not path.endswith(".yaml") or "/contexts/" not in path and "/schemas/" not in path:
                continue
            released, current = released_source(self.tag, path), (ROOT / path)
            if released is None or not current.is_file():
                continue
            if declared_version(released) != declared_version(current.read_text()):
                moved[path.split("/")[0]].add("{{%s_%s}}" % (Path(path).parent.name.rstrip("s"), Path(path).stem))
        if not any(moved.values()):
            return
        for package in PACKAGES:
            for kind in ("steps", "workflows"):
                for path in sorted((ROOT / package / kind).glob("*.yaml")):
                    text = path.read_text()
                    named = sorted(alias for alias in moved[package] if alias in text)
                    if not named:
                        continue
                    relative = str(path.relative_to(ROOT))
                    released = released_source(self.tag, relative)
                    if released is None:
                        continue
                    self.assertNotEqual(declared_version(released), declared_version(text),
                                        f"{relative} references {named} whose version moved since {self.tag}, "
                                        f"so its own version has to move too")

    def test_a_changed_package_declares_a_new_package_version(self):
        for package in PACKAGES:
            if not any(path.startswith(f"{package}/") for path in self.changed):
                continue
            manifest = f"{package}/workflow.yaml"
            released = released_source(self.tag, manifest)
            if released is None:
                continue  # First publication of this package has no older version.
            current = (ROOT / manifest).read_text()
            for field in ("  version: ", "version: "):
                before = next((line for line in released.splitlines() if line.startswith(field)), None)
                after = next((line for line in current.splitlines() if line.startswith(field)), None)
                self.assertNotEqual(before, after, f"{package} changed since {self.tag} while {manifest} still declares {before!r}")


class TagBaselineTest(unittest.TestCase):
    def test_tagged_package_change_still_requires_version_bump(self):
        with tempfile.TemporaryDirectory(prefix="aif-release-base-") as temporary:
            root = Path(temporary)
            with patch.object(sys.modules[__name__], "ROOT", root):
                git("init", "-q", "-b", "main")
                git("config", "user.name", "Release baseline fixture")
                git("config", "user.email", "fixture@example.invalid")
                git("config", "commit.gpgsign", "false")
                package = root / "aif-classic"
                package.mkdir()
                (package / "workflow.yaml").write_text("package:\n  version: 1.0.0\nversion: 1.0.0\n")
                documentation = package / "README.md"
                documentation.write_text("before\n")
                git("add", ".")
                git("commit", "-qm", "release")
                git("tag", "v1.0.0")
                documentation.write_text("after\n")
                git("add", ".")
                git("commit", "-qm", "candidate")
                git("tag", "v1.1.0-rc1")
                for tag in (None, "v1.1.0"):
                    if tag:
                        git("tag", tag)
                    with self.subTest(tag=tag):
                        guard = ReleasedVersionTest("test_a_changed_package_declares_a_new_package_version")
                        result = guard.run()
                        self.assertEqual(guard.tag, "v1.0.0")
                        self.assertEqual(len(result.failures), 1, result)


if __name__ == "__main__":
    unittest.main()
