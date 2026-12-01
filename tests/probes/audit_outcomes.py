#!/usr/bin/env python3
"""Reach the audited Classic stopping paths on released Pri-Fly."""

import argparse
import json
from pathlib import Path
import tempfile

from classic_epic import EpicStand
from readability_compare import input_value, submit
import run_check as host
from shipping_task_limit import Stand, submit_plan
import verify
from fixture_environment import scratch_root


CASES = {
    "review": "aif-review-challenge-bridge",
    "improve": "aif-improve-bridge",
    "gate": "aif-verify-bridge",
}


def drive(stand, run_id, case, epic):
    target = CASES[case]
    for _ in range(16):
        if epic:
            stand.tick()
        else:
            stand.call("run", "drive", run_id)
        tasks = stand.call("session", "task", "--run", run_id, "--all")["tasks"]
        if not tasks:
            raise AssertionError(f"Run never reached {target}")
        task, = tasks
        bridge = task["skill_refs"][0]["id"].rsplit("/", 1)[-1]
        if bridge == target:
            if case == "gate":
                gate = {**host.GATE_PASSED, "blocking": False, "blocking_owner_only": True}
                refusal = submit(stand.binary, stand.authority, run_id, task, "pass",
                                 {"gate": gate}, expect_ok=False)
                assert "schema_invalid" in str(refusal) and "blocking" in str(refusal), refusal
                assert stand.state(run_id)["run"]["status"] == "running"
                submit(stand.binary, stand.authority, run_id, task, "pass", {"gate": host.GATE_PASSED})
                return "schema_invalid"
            submit(stand.binary, stand.authority, run_id, task, "no_work", {})
            return "no_work"
        if bridge == "aif-plan-bridge":
            host.answer(task, "pass")
            submit_plan(stand, run_id, task, ".ai-factory/PLAN.md")
        else:
            _, verdict, values = host.answer(task, "pass")
            assert verdict is not None, bridge
            submit(stand.binary, stand.authority, run_id, task, verdict, values)
    raise AssertionError(f"Run never reached {target}")


def check(binary, package, case):
    epic = package == "epic-classic"
    stand = EpicStand(binary) if epic else Stand(binary, package)
    try:
        if epic:
            stand.configure()
            stand.open()
            run_id = stand.launch("B")
        else:
            if case != "improve":
                (stand.folder / "extend.yaml").write_text("authoring: prifly-extension/5\nexclude: [improve]\n")
            stand.commit()
            task_file, _ = stand.taskfile(20)
            run_id = stand.start(task_file)
        observation = drive(stand, run_id, case, epic)
        if case == "gate":
            return {"package": package, "case": case, "refusal": observation}
        if epic:
            stand.tick()
        else:
            stand.call("run", "drive", run_id)
        run = stand.state(run_id)["run"]
        assert (run["status"], run.get("outcome")) == ("completed", "rejected"), run["diagnostics"]
        assert run["output_artifacts"] == {}, run["output_artifacts"]
        assert not any(d["code"] in {"unhandled_child_outcome", "unhandled_outcome"} for d in run["diagnostics"])
        continued = stand.call("project", "continue", "--repository", stand.repo, "--launch", package,
                               "--source-run", run_id, "--host", "codex-app" if epic else "codex-cli", "--prepare")
        assert continued["recovery"]["frontier_stage_id"] == case, continued["recovery"]
        return {"package": package, "case": case, "outcome": run["outcome"], "continue_frontier": case}
    finally:
        stand.close()


def check_fanout(binary, case):
    with tempfile.TemporaryDirectory(prefix="audit-fanout-", dir=scratch_root()) as directory:
        root = Path(directory)
        repository, authority = verify.prepare_repository(binary, root)
        runs = []

        def call(*args):
            return verify.run(binary, "--project", authority, *args)

        try:
            verify.git("-C", repository, "add", "-A")
            verify.git("-C", repository, "commit", "-qm", "Fanout outcome fixture")
            plan = verify.ROOT / "examples/fanout-fix/plan.json"
            args = ("--repository", repository, "--host", "codex-cli", "--launch", "aif-fanout",
                    "--workspace", "worktree", "--input", f"plan={plan}")
            prepared = call("project", "questionnaire", *args, "--prepare")
            start = call("project", "start", *args, "--expected-launch-digest", prepared["review_digest"])
            run_id = start["run"]["run"]["id"]
            runs.append(run_id)
            chosen = False
            for _ in range(6):
                call("run", "drive", run_id)
                tasks = call("session", "task", "--run", run_id, "--all")["tasks"]
                if not tasks:
                    break
                for task in tasks:
                    outputs = task["context"]["outputs"]
                    if "selection" in outputs:
                        assert case != "pass", task
                        if case == "apply":
                            selection = {"accepted": ["one"], "rejected": [], "reason": "Fixture owner selected one suggestion"}
                            submit(binary, authority, run_id, task, "pass", {"selection": selection})
                        else:
                            submit(binary, authority, run_id, task, case, {})
                        chosen = True
                    elif "plan" in outputs:
                        assert case == "apply", task
                        assert input_value(task, "selection")["accepted"] == ["one"]
                        updated_plan = input_value(task, "plan")
                        updated_plan["summary"] += " with the accepted suggestion"
                        submit(binary, authority, run_id, task, "pass", {"plan": updated_plan})
                    else:
                        profile = input_value(task, "profile")
                        proposal = {"profile": profile["name"], "verdict": "no_changes_needed", "suggestions": []}
                        if case != "pass":
                            proposal.update(verdict="changes_suggested", suggestions=[{
                                "id": "one", "description": "One small improvement",
                                "rationale": "Fixture requests a choice",
                            }])
                        submit(binary, authority, run_id, task, "needs_revision" if proposal["suggestions"] else "pass",
                               {"proposal": proposal})
            run = call("run", "status", run_id)["run"]
            expected = "succeeded" if case in ("pass", "apply") else "rejected"
            assert (run["status"], run["outcome"]) == ("completed", expected), run
            assert chosen == (case != "pass")
            if case == "pass":
                assert run["output_artifacts"]["plan"] == run["input_artifacts"]["plan"], run
            elif case == "apply":
                assert run["output_artifacts"]["plan"]["digest"] != run["input_artifacts"]["plan"]["digest"], run
            else:
                assert run["output_artifacts"] == {}, run["output_artifacts"]
            return {"package": "aif-fanout", "case": case, "outcome": expected}
        finally:
            host.clean(binary, authority, runs)
            verify.forget_authority(authority)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True, type=Path)
    parser.add_argument("--package", choices=("aif-classic", "aif-profiled", "epic-classic", "aif-fanout"), required=True)
    parser.add_argument("--case", choices=(*CASES, "fanout"), required=True)
    args = parser.parse_args()
    binary = args.binary.resolve(strict=True)
    if (args.package == "aif-fanout") != (args.case == "fanout"):
        parser.error("The fanout case requires --package aif-fanout and vice versa")
    result = ([check_fanout(binary, case) for case in ("pass", "apply", "no_work", "blocked")]
              if args.case == "fanout" else check(binary, args.package, args.case))
    print(json.dumps(result))
