#!/usr/bin/env python3
"""Exercise the public UI/UX Call at Fix's typed before-quality point."""

import argparse
import json
from pathlib import Path
import shutil
import sys

from shipping_task_limit import Stand, digest, fix_check, input_value, verify, write


EXAMPLE = verify.ROOT / "examples/fix-uiux"
REVIEW_TASK = "aif-product:schema/review-task"
LONG_TASK = verify.ROOT / "examples/task-description-limit/fix-task.json"


class FixWithUiux(Stand):
    def options(self, file, profile="default"):
        return super().options(file, profile) + ("--allow-execution",)


def setup(stand):
    packages = stand.call("package", "list")["packages"]
    assert len(packages) == 1, packages
    assert (packages[0]["ref"]["id"], packages[0]["ref"]["version"]) == (
        "aif:package/composition-contracts", "2.0.0"
    )
    assert not packages[0]["dependencies"]
    assert not any(c["id"] == "aif:schema/task" for c in packages[0]["component_refs"])

    shutil.copyfile(EXAMPLE / "extend.yaml", stand.folder / "extend.yaml")
    shutil.copytree(EXAMPLE / "project", stand.folder / "project")
    shutil.copyfile(verify.ROOT / "aif-ui-ux/examples/configuration.json",
                    stand.folder / "project/files/uiux-configuration.json")
    stand.call("project", "local", "set", "--repository", stand.repo,
               "--allow-executable", "python=" + str(Path(sys.executable).resolve()))
    (stand.repo / "calc.py").write_text(fix_check.BAD)


def compile_with_limit(stand, limit):
    output = stand.root / f"compiled-{limit}"
    compiled, docs = verify.compile_package(stand.binary, stand.authority, stand.repo,
                                             "aif-fix", output, profile="default")
    local = docs["aif-example:step/prepare-uiux"]
    source = docs["aif-fix:workflow/fix"]["inputs"]["task"]["schema_ref"]
    assert local["inputs"]["task"]["schema_ref"] == source
    schema = next(c for c in compiled["components"] if c["ref"] == source)
    assert json.loads((output / schema["path"]).read_bytes())["properties"]["description"]["maxLength"] == limit
    shared = local["outputs"]["review_task"]["schema_ref"]
    assert shared["id"] == REVIEW_TASK and shared != source
    for component in ("aif-product:workflow/review-for-change", "aif-product:step/applicability",
                      "aif-product:step/guard-applicability"):
        assert docs[component]["inputs"]["task"]["schema_ref"] == shared
    assert [name for name in docs if name.startswith("aif-example:step/")] == ["aif-example:step/prepare-uiux"]
    return source


def exported(stand, ref):
    file = stand.root / "artifact-ref.json"
    output = stand.root / "artifact.json"
    write(file, ref)
    output.unlink(missing_ok=True)
    stand.call("artifact", "export", "--ref", file, "--output", output)
    raw = output.read_bytes()
    assert digest(raw) == ref["digest"]
    return raw


def reject_direct_binding(stand):
    wrapper = stand.folder / "project/workflows/fix-uiux.yaml"
    original = wrapper.read_text()
    changed = original.replace("task: $stages.prepare.review_task", "task: $inputs.task")
    assert changed != original
    try:
        wrapper.write_text(changed)
        stand.refused("project", "compile", "--repository", stand.repo, "--package", "aif-fix",
                      "--host", "codex-cli", "--output", stand.root / "wrong-schema",
                      code="port_type_mismatch")
    finally:
        wrapper.write_text(original)


def drive(stand, run_id, taskfile, applicability="not-required"):
    expected = json.loads(taskfile.read_bytes())
    actor = fix_check.Host(stand.binary, stand.authority, "direct", "default")
    source_task = stand.state(run_id)["run"]["input_artifacts"]["task"]
    report = None
    result = {"description_length": len(expected["description"]), "task_digest": source_task["digest"]}
    for _ in range(30):
        stand.call("run", "drive", run_id)
        tasks = stand.call("session", "task", "--run", run_id, "--all")["tasks"]
        if not tasks:
            state = stand.state(run_id)["run"]
            outcome = {"not-required": "succeeded", "unknown": "rejected"}[applicability]
            assert report and state["outcome"] == outcome, state
            assert any(event["step"] == "check-change" for event in actor.seen) == (outcome == "succeeded")
            return {**result, "outcome": outcome}
        for task in tasks:
            role = task["skill_refs"][0]["id"].rsplit("/", 1)[-1].removesuffix("-bridge")
            actor.seen.append({"step": role})
            if role == "applicability":
                forwarded = task["context"]["inputs"]["task"]["ref"]
                assert forwarded != source_task and input_value(task, "task") == expected
                assert exported(stand, source_task) == exported(stand, forwarded)
                report = {"status": applicability,
                          "reason": "Scripted applicability decision", "task_digest": forwarded["digest"],
                          "candidate": input_value(task, "candidate")}
                verdict, values = "pass", {"applicability": report}
            elif role == "environment":
                assert applicability == "required" and report
                configuration = input_value(task, "configuration")
                assert all(configuration[lens]["base_commit"] == report["candidate"]["base_commit"]
                           for lens in ("ui", "ux"))
                return {**result, "boundary": "environment"}
            else:
                if role == "check-change":
                    assert applicability == "not-required" and report
                    assert report["task_digest"] == source_task["digest"]
                    original, assessment = input_value(task, "implementation")["reports"][-2:]
                    assert json.loads(exported(stand, original)) == report
                    assert json.loads(exported(stand, assessment)) == {**report, "source_report": original}
                verdict, values = actor.answer(task, role)
            assert not actor.submit(run_id, task, verdict, values)
    raise AssertionError("Public Fix UI/UX turn limit")


def check(binary):
    stand = FixWithUiux(binary, "aif-fix")
    try:
        setup(stand)
        stand.commit()
        source = compile_with_limit(stand, 12000)
        short = stand.root / "short.json"
        write(short, {"title": "Fix arithmetic regression", "description": "Make total(2) return 2."})
        normal = drive(stand, stand.start(short, "default"), short)

        stand.owner(32000)
        stand.commit()
        assert compile_with_limit(stand, 32000) != source
        reject_direct_binding(stand)
        long = drive(stand, stand.start(LONG_TASK, "default"), LONG_TASK)
        blocked_run = stand.start(LONG_TASK, "default")
        blocked = drive(stand, blocked_run, LONG_TASK, applicability="unknown")
        options = ("project", "continue", "--repository", stand.repo, "--launch", "aif-fix",
                   "--source-run", blocked_run, "--host", "codex-cli", "--allow-execution")
        prepared = stand.call(*options, "--prepare")
        assert prepared["recovery"]["frontier_stage_id"] == "quality"
        continued = stand.call(*options, "--expected-launch-digest", prepared["review_digest"])
        run_id = continued["run"]["run"]["id"]
        stand.runs.append(run_id)
        required = drive(stand, run_id, LONG_TASK, applicability="required")
        assert required["task_digest"] == blocked["task_digest"]
        return {"short": normal, "long": long, "blocked": blocked, "continued": required,
                "direct_binding": "port_type_mismatch"}
    finally:
        stand.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(check(args.binary.resolve(strict=True))))
