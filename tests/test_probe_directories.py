"""Manual probe commands must leave a caller's existing directory intact."""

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


if __name__ == "__main__":
    unittest.main()
