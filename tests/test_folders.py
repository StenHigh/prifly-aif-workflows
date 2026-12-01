#!/usr/bin/env python3
"""Static authoring contract of the AI Factory folders: distinct roles and pinned inventory."""

from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
CLASSIC = ROOT / "aif-classic"
FANOUT = ROOT / "aif-fanout"
FIX = ROOT / "aif-fix"
EVIDENCE = ROOT / "aif-review-evidence"
PRODUCT = ROOT / "aif-ui-ux"
FEATURE = ROOT / "aif-feature"
TEST_AUDIT = ROOT / "openclaw-test-audit"


class WorkflowFolderTest(unittest.TestCase):
    def test_folders_are_marked_workflow_folders(self):
        folders = (CLASSIC, FANOUT, FIX, EVIDENCE, PRODUCT, FEATURE, TEST_AUDIT)
        names = {folder.name for folder in folders}
        self.assertEqual(names, {path.parent.name for path in ROOT.glob("*/workflow.yaml")})
        self.assertEqual(names, {path.stem for path in (ROOT / "catalog").glob("*.yaml")})
        for folder in folders:
            workflow = (folder / "workflow.yaml").read_text()
            self.assertTrue(workflow.startswith("authoring: prifly-project-workflow/3\n"), folder)
            extension = (folder / "extend.yaml").read_text()
            self.assertRegex(extension, r"(?m)^authoring: prifly-extension/5$", folder)
            # Since Pri-Fly 0.13.24 `project/` inside a package folder is the
            # project's own subtree, carried across `workflows update` like
            # extend.yaml. An upstream package that ships one is refused by
            # `workflows add` and `workflows update` since 0.13.25 (on 0.13.24
            # only `update`, and only once the project has a `project/` of its
            # own — `add` installed it silently as the team's files, and
            # `update` then never touched it). `compile` never
            # refuses: in an installed copy the folder is exactly where it
            # belongs, so this guard is what stands between the source tree and
            # that refusal.
            self.assertFalse((folder / "project").exists(), f"{folder} ships a project/ subtree, which belongs to the installing project")
            self.assertEqual(list(folder.rglob("*.yaml.tmpl")), [])
            yaml_sources = [item.read_text() for item in folder.rglob("*.yaml")]
            self.assertFalse(any(line.strip() == "---" for source in yaml_sources for line in source.splitlines()), folder)

    def test_classic_decision_catalog_names_its_own_install_path(self):
        for folder in (CLASSIC, FIX, FEATURE):
            workflow = (folder / "workflow.yaml").read_text()
            self.assertIn("decision_catalog:", workflow)
            entries = [line.strip()[2:] for line in workflow.splitlines() if line.strip().startswith("- .prifly/workflows/")]
            self.assertTrue(entries, f"{folder} declared no measured decision catalog paths")
            for path in entries:
                self.assertTrue(path.startswith(f".prifly/workflows/{folder.name}/decisions/"), path)
                self.assertTrue((folder / path.split(f"{folder.name}/", 1)[1]).is_file(), path)

    def test_classic_inventory_records_the_skill_revisions_it_was_written_against(self):
        # This compares the document with itself on purpose: the skills live on
        # the host, not here, so the only thing a static gate can hold is that
        # the provenance record was not quietly dropped.
        inventory = (CLASSIC / "decisions" / "INVENTORY.md").read_text()
        # ai-factory 2.19.0: plan, implement, commit (unchanged since 2.18.1).
        for skill_hash in (
            "086d68806b9c8a27d8de51ae6389492715e9b4caa5abb277f9bc02fde047fe9d",
            "0269d7931c6a0c001c1fe6c99fec98b0a466e177259c302033fd4f02e5f8ae19",
            "3dbeec8295c3cc592faf67d1669295803d472944c30ee7daeb8d330b0c9c9028",
        ):
            self.assertIn(skill_hash, inventory)
        # The security step pins the skill under the name upstream ships, not
        # the one a host may have copied it to.
        self.assertIn("path: aif-security-checklist/SKILL.md", (CLASSIC / "contexts" / "aif-security.yaml").read_text())
        self.assertIn("not a Pri-Fly decision", inventory)
        self.assertIn("when: {answers: {roadmap_linkage: link}}", (CLASSIC / "decisions" / "plan" / "roadmap-milestone.yaml").read_text())

    def test_the_commented_extension_example_would_compile(self):
        # A commented example is invisible to the compiler, so it rots while the
        # contract moves. The pilot uncommented this one and was refused.
        example = [line for line in (CLASSIC / "extend.yaml").read_text().splitlines() if line.startswith("#     on: {")]
        self.assertEqual(len(example), 1, example)
        for verdict in ("pass", "fail", "needs_revision", "no_work"):
            self.assertIn(verdict + ":", example[0], example[0])
        # The root is on WorkflowRevision v6: an insertion answers for `blocked`
        # too, and one copied without this line is refused `missing_handler`.
        self.assertIn("#     impossible_verdicts: [blocked]\n", (CLASSIC / "extend.yaml").read_text())
        # The prose example rots the same way: it named `choose-verify` for a
        # release after that stage was gone, and a reader copying it was refused
        # `project_extension_unknown_stage`. Every stage a `between` names,
        # commented or not, has to exist in the root graph it points at.
        stages = {line[2:-1] for line in (CLASSIC / "workflow.yaml").read_text().splitlines() if re.fullmatch(r"  [a-z-]+:", line)}
        named = re.findall(r"between: \{from: ([a-z-]+), to: ([a-z-]+)\}", (CLASSIC / "extend.yaml").read_text())
        self.assertGreaterEqual(len(named), 2, named)
        for pair in named:
            for stage in pair:
                self.assertIn(stage, stages, f"extend.yaml names stage {stage!r}, which the root graph does not have")

    def test_classic_is_sequential_and_fanout_is_parallel(self):
        classic_workflows = sorted((CLASSIC / "workflows").rglob("*.yaml"))
        # The plan is what a repeat carries forward; everything else it binds is
        # constant, so a match on the plan alone keeps this check about ordering.
        self.assertEqual(sum(item.read_text().count("next_bindings: {plan: $iteration.plan") for item in classic_workflows), 2)
        self.assertFalse(any("kind: parallel" in item.read_text() for item in classic_workflows))
        fanout_workflows = sorted((FANOUT / "workflows").rglob("*.yaml"))
        self.assertTrue(any("kind: parallel" in item.read_text() for item in fanout_workflows))
        self.assertFalse(any("opus" in item.read_text() or "sonnet" in item.read_text() for item in fanout_workflows))

    def test_gate_needs_revision_reaches_the_existing_decision(self):
        for name in ("verify-once.yaml", "review-once.yaml"):
            workflow = (CLASSIC / "workflows" / name).read_text()
            self.assertIn("needs_revision: decide", workflow, name)
            self.assertNotIn("needs_revision: inconclusive", workflow, name)
        for name in ("aif-verify-bridge.yaml", "aif-review-bridge.yaml"):
            bridge = (CLASSIC / "contexts" / name).read_text()
            source = re.search(r"^source: \.prifly/workflows/aif-classic/(.+)$", bridge, re.MULTILINE)
            if source:
                bridge = (CLASSIC / source.group(1)).read_text()
            # Both inline YAML and a Markdown source carry the same instruction.
            self.assertIn("with a usable gate takes that same decision", " ".join(bridge.split()), name)


if __name__ == "__main__":
    unittest.main()
