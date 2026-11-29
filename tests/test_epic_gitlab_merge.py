"""Journal recovery on both sides of a GitLab merge response."""

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

MERGER = Path(__file__).resolve().parents[1] / "examples/classic-epic/gitlab_merge.py"
spec = importlib.util.spec_from_file_location("gitlab_merge", MERGER)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class Interrupted(Exception):
    pass


class GitLabFixture(module.GitLabEpic):
    def __init__(self, journal, cut):
        super().__init__(None, None, None, 1, "epic", "coordinator", journal)
        self.cut = cut
        self.merged = False
        self.puts = 0
        self.pipeline_checks = 0
        self.confirmation = None

    def view(self):
        return {"status": "active", "version": 1, "tasks": [
            {"definition": {"id": task}, "state": {"run_id": task, **(
                {"confirmation": self.confirmation} if task == "B" and self.confirmation else {})}}
            for task in ("B", "C")
        ]}

    def review(self, run_id):
        return {"implementation": run_id}, "head-" + run_id, "gate-" + run_id

    def read_mr(self, number, head, source):
        return {"state": "merged" if self.merged else "opened", "draft": False,
                "has_conflicts": False, "detailed_merge_status": "mergeable",
                "merge_commit_sha": "merge-B" if self.merged else None, "web_url": "https://example.invalid/mr"}

    def target_sha(self):
        return "target"

    def check_pipeline(self, mr, head, jobs):
        self.pipeline_checks += 1
        return self.pipeline_checks

    def api(self, resource="", *, method="GET", payload=None):
        assert method == "PUT" and payload["sha"] == "head-B"
        cut, self.cut = self.cut, None
        if cut == "before":
            raise Interrupted("Before PUT")
        self.puts += 1
        self.merged = True
        if cut == "after":
            raise Interrupted("After PUT")
        return {}

    def git(self, *args):
        assert args[:2] == ("merge-base", "--is-ancestor")

    def core(self, *args):
        assert args[:3] == ("project", "epic", "command")
        self.confirmation = json.loads(args[-1].read_text())["confirmation"]


class JournalTest(unittest.TestCase):
    def test_retry_requires_explicit_intent_and_a_fresh_pipeline(self):
        with tempfile.TemporaryDirectory() as directory:
            merger = GitLabFixture(Path(directory), "before")
            args = ("B", 1, "task-b", ["acceptance"])
            with self.assertRaises(Interrupted):
                merger.merge(*args)
            with self.assertRaisesRegex(RuntimeError, "unresolved"):
                merger.merge(*args)
            with self.assertRaisesRegex(RuntimeError, "previous merge"):
                merger.merge("C", 2, "task-c", ["acceptance"], retry_pending=True)
            with self.assertRaisesRegex(RuntimeError, "required jobs"):
                merger.merge("B", 1, "task-b", ["different"], retry_pending=True)
            self.assertEqual(merger.puts, 0)
            self.assertEqual(merger.merge(*args, retry_pending=True)["pipeline"], 2)
            self.assertEqual(merger.puts, 1)
            self.assertEqual(merger.merge(*args)["pipeline"], 2)
            self.assertEqual(merger.puts, 1)

    def test_lost_response_reconciles_without_a_second_put(self):
        with tempfile.TemporaryDirectory() as directory:
            merger = GitLabFixture(Path(directory), "after")
            args = ("B", 1, "task-b", ["acceptance"])
            with self.assertRaises(Interrupted):
                merger.merge(*args)
            self.assertEqual(merger.merge(*args)["merge_sha"], "merge-B")
            self.assertEqual((merger.puts, merger.pipeline_checks), (1, 1))


if __name__ == "__main__":
    unittest.main()
