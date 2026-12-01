"""Manual probe commands must leave a caller's existing directory intact."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

PROBES = Path(__file__).resolve().parent / "probes"


class ProbeDirectoryTest(unittest.TestCase):
    def test_existing_directories_are_not_reused_or_deleted(self):
        commands = {
            "capture_check.py": ("--work",),
            "shapes_check.py": ("--work",),
            "frozen_stand.py": ("build", "--at"),
        }
        for script, options in commands.items():
            with self.subTest(script=script), tempfile.TemporaryDirectory() as path:
                marker = Path(path) / "owner.txt"
                marker.write_text("preserve")
                result = subprocess.run(
                    [sys.executable, "-B", str(PROBES / script), *options, path,
                     "--binary", sys.executable],
                    capture_output=True, text=True, timeout=20,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("FileExistsError", result.stderr)
                self.assertEqual(marker.read_text(), "preserve")


    def test_next_probe_cleans_interrupted_work_path(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            work = root / "manual" / "capture"
            env = {**os.environ, "TMPDIR": str(root), "PYTHONPATH": str(PROBES.parent)}
            stopped = subprocess.run([sys.executable, "-B", "-c", """
import os, sys
from pathlib import Path
from fixture_environment import probe_directory
with probe_directory("capture-", Path(sys.argv[1])) as fixture:
    (fixture / "data").touch()
    os._exit(7)
""", str(work)], env=env, timeout=20)
            self.assertEqual(stopped.returncode, 7)
            self.assertTrue((work / "data").is_file())
            fixture = work.resolve(strict=True)
            subprocess.run([sys.executable, "-B", "-c",
                            "from fixture_environment import scratch_root; scratch_root()"],
                           check=True, env=env, timeout=20)
            self.assertFalse(os.path.lexists(work))
            self.assertFalse(fixture.exists())


if __name__ == "__main__":
    unittest.main()
