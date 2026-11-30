import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "aif-classic/files"))
from capture_review_commit import capture


class ReviewCommitTest(unittest.TestCase):
    def test_patch_uses_attributes_from_the_repaired_commit(self):
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder)

            def git(*args):
                return subprocess.check_output(["git", "-C", repo, *args], text=True).strip()

            git("init", "--quiet")
            git("config", "user.name", "Review fixture")
            git("config", "user.email", "review@example.test")
            git("config", "commit.gpgsign", "false")
            git("commit", "--quiet", "--allow-empty", "-m", "Base")
            base = git("rev-parse", "HEAD")
            (repo / "note.txt").write_text("accepted repair\n")
            (repo / "opaque.txt").write_text("content marked binary\n")
            attributes = repo / ".gitattributes"
            attributes.write_text("opaque.txt -diff\n")
            git("add", ".")
            git("commit", "--quiet", "-m", "Repair")
            fixed = git("rev-parse", "HEAD")
            implementation = {"base_commit": base, "head_commit": fixed}
            sealed = capture(repo, implementation)
            self.assertIn("+accepted repair", sealed["patch"])
            self.assertNotIn("+content marked binary", sealed["patch"])

            attributes.write_text("note.txt -diff\nopaque.txt diff\n")
            git("add", ".gitattributes")
            git("commit", "--quiet", "-m", "Later attributes")
            attributes.write_text("*.txt -diff\n")
            git("add", ".gitattributes")
            attributes.write_text("*.txt diff\n")
            (repo / ".git/info/attributes").write_text("note.txt -diff\nopaque.txt diff\n")
            self.assertEqual(capture(repo, implementation), sealed)


if __name__ == "__main__":
    unittest.main()
