"""Installer regressions. No process, provider or network is needed."""

import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import yaml


SOURCE = Path(__file__).resolve().parents[1] / "examples/classic-go-tests"
spec = importlib.util.spec_from_file_location("pilot_setup", SOURCE / "setup.py")
pilot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pilot)


class ClassicGoTestsInstaller(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.project = self.repo / ".prifly/project.yaml"
        self.base = self.project.parent / "workflows/aif-classic"
        self.target = self.base.parent / pilot.NAME
        self.base.mkdir(parents=True)
        self.project.write_text("""schema_version: prifly-project-profile/5
packages:
  aif-classic: {source: .prifly/workflows/aif-classic}
launches:
  aif-classic: {kind: workflow, workflow: .prifly/workflows/aif-classic/workflow.yaml}
""")
        self.original = self.project.read_bytes()
        (self.base / "extend.yaml").write_text("authoring: prifly-extension/5\n")

    def install(self):
        with patch.object(pilot.subprocess, "check_output", side_effect=[
            b'{"profiles":[{"capabilities":["test_offload_admission"]}]}',
            b"worker", b"remote", b"snapshot",
        ]):
            pilot.setup("prifly", self.repo, self.repo)

    def test_last_layer_supplies_heavy_when_extend_has_no_override(self):
        layers = self.project.parent / "layers"
        layers.mkdir()
        for name, limit, stage in (("first", 1, "implement"), ("last", 2, "verify")):
            (layers / f"{name}.yaml").write_text(
                f"authoring: prifly-extension/5\nresources: {{heavy: {{limit: {limit}, stages: [{stage}]}}}}\n")
        (self.base / "extend.yaml").write_text(
            "authoring: prifly-extension/5\nlayers: [../../layers/first.yaml, ../../layers/last.yaml]\n")
        self.install()
        heavy = yaml.safe_load((self.target / "extend.yaml").read_text())["resources"]["heavy"]
        self.assertEqual(heavy, {"limit": 2, "stages": ["verify", "tests"], "offload_stages": ["tests"]})

    def test_extend_overrides_earlier_heavy_without_combining_limits(self):
        (self.base / "layer.yaml").write_text(
            "authoring: prifly-extension/5\nresources: {heavy: {limit: 3, stages: [verify]}}\n")
        (self.base / "extend.yaml").write_text(
            "authoring: prifly-extension/5\nlayers: [layer.yaml]\nresources: {heavy: {stages: [implement]}}\n")
        self.install()
        heavy = yaml.safe_load((self.target / "extend.yaml").read_text())["resources"]["heavy"]
        self.assertEqual(heavy, {"stages": ["implement", "tests"], "offload_stages": ["tests"]})

    def test_profile_write_failure_leaves_install_retryable(self):
        with patch.object(Path, "replace", side_effect=OSError("profile write failed")):
            with self.assertRaises(OSError):
                self.install()
        self.assertEqual(self.project.read_bytes(), self.original)
        self.assertFalse(self.target.exists())
        self.install()
        self.assertTrue(self.target.exists())


if __name__ == "__main__":
    unittest.main()
