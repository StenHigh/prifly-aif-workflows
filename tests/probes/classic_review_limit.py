#!/usr/bin/env python3
"""Exercise the ordinary Classic review limit with released Core and real Git commits."""

import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys

from classic_epic import EpicStand
from readability_compare import input_value, submit
from shipping_task_limit import verify, write
import run_check as host


def boundary(binary, rounds=1, *, blocked=False):
    # EpicStand only enables Epic when configure() is called. Use its ordinary Classic launch here.
    stand = EpicStand(binary)
    try:
        write(stand.folder / "extend.yaml", {
            "authoring": "prifly-extension/5", "profile": "fast", "exclude": ["improve"],
            "settings": {"review-batch": {"review_round_limit": rounds}},
        })
        stand.commit()
        task_file, _ = stand.taskfile(32)
        run_id = stand.start(task_file)
        reviews, fixes = [], []
        for _ in range(12 + 4 * rounds):
            stand.call("run", "drive", run_id)
            task = stand.task(run_id)
            if task is None:
                break
            role = task["skill_refs"][0]["id"].split("/")[-1]
            assert role != "aif-commit-bridge", "a pending repair reached commit"
            if role == "aif-review-bridge":
                reviews.append(input_value(task, "implementation")["head_commit"])
                if blocked:
                    submit(binary, stand.authority, run_id, task, "blocked", {"gate": {**host.GATE_BLOCKED, "gate": "review"}})
                    continue
                findings = ["Repeated finding", f"Finding in round {len(reviews)}"]
                gate = {**host.GATE_PASSED, "gate": "review", "blocking": True, "status": "failed",
                        "suggested_next": "/aif-fix", "findings": findings}
                submit(binary, stand.authority, run_id, task, "pass", {"gate": gate})
                continue
            stand.reply(run_id, task, len(reviews), clean=False)
            if role == "aif-fix-bridge":
                fixes.append(host.git_out(task["repository_workspace"], "rev-parse", "HEAD"))
        else:
            raise AssertionError("Classic did not finish its ordinary review rounds")
        state = stand.state(run_id)["run"]
        assert (state["interaction_mode"], state["status"], state["outcome"]) == ("with_human", "completed", "partial")
        assert stand.call("run", "decisions", run_id)["pending"] is None
        command = [
            sys.executable, "-B", str(verify.ROOT / "tools/review_limit.py"),
            "--binary", str(binary), "--project", str(stand.authority), "--run", run_id,
        ]
        if blocked:
            assert len(reviews) == 1 and not fixes
            refused = subprocess.run(command, env=verify.cli_environment(), capture_output=True, text=True)
            assert refused.returncode and "ordinary review limit" in refused.stderr and not refused.stdout
            assert stand.state(run_id)["run"] == state
            return
        assert len(reviews) == len(fixes) == rounds and fixes[-1] != reviews[-1]
        evidence = json.loads(subprocess.check_output(command, env=verify.cli_environment()))
        assert evidence["run_id"] == run_id and evidence["round"] == evidence["limit"] == rounds
        assert evidence["previous_review"]["gate"] == gate
        assert evidence["previous_review"]["output"] == state["output_artifacts"]["gate"]
        assert evidence["last_fix"]["summary"] == "Synthetic readability probe"
        comparison = evidence["comparison"]
        if rounds == 1:
            assert comparison["status"] == "unavailable" and comparison["reason"] == "first_round"
        else:
            assert comparison["repeated"] == ["Repeated finding"]
            assert comparison["new"] == [f"Finding in round {rounds}"]
        assert evidence["implementation"]["head_commit"] in evidence["question"]
        assert stand.state(run_id)["run"] == state
        assert evidence["reviewed_commit"] == reviews[-1] and evidence["implementation"]["head_commit"] == fixes[-1]
        return evidence
    finally:
        stand.close()


def exact_review(binary, package):
    stand = EpicStand(binary)
    try:
        example = verify.ROOT / "examples/review-limit"
        shutil.copytree(example / "review-commit", stand.folder.parent / "review-commit")
        project = stand.repo / ".prifly/project.yaml"
        project.write_text((example / "project.yaml").read_text().replace("aif-classic", package))
        if package == "aif-profiled":
            overlay = stand.folder.parent / "review-commit/extend.yaml"
            overlay.write_text(overlay.read_text().replace("aif-classic", package))
        stand.call("project", "local", "set", "--repository", stand.repo,
                   "--allow-executable", "python=" + str(Path(sys.executable).resolve()))
        stand.commit()
        base = host.git_out(stand.repo, "rev-parse", "HEAD")
        subject = stand.repo / "change.txt"
        subject.write_text("accepted repair\n")
        stand.commit()
        fixed = host.git_out(stand.repo, "rev-parse", "HEAD")
        subject.write_text("later commit\n")
        stand.commit()
        implementation = {"base_commit": base, "head_commit": fixed, "changed_files": ["change.txt"]}
        gate = {**host.GATE_PASSED, "gate": "review", "status": "failed", "blocking": True,
                "findings": ["Previous blocker"], "suggested_next": "/aif-fix"}
        cases = ("clean", "findings", "blocked", "wrong-commit", "missing-commit") if package == "aif-classic" else ("clean",)
        for case in cases:
            check_one_review(stand, case, implementation, gate, subject, package)
    finally:
        stand.close()


def check_one_review(stand, case, implementation, previous_gate, subject, package):
    fixed = implementation["head_commit"]
    request = dict(implementation)
    if case == "missing-commit":
        request["head_commit"] = "0" * 40
    write(stand.root / "implementation.json", request)
    write(stand.root / "gate.json", previous_gate)
    options = ("--repository", stand.repo, "--launch", "review-commit", "--host", "codex-cli",
               "--workspace", "checkout" if case == "clean" else "worktree", "--allow-execution",
               "--input", f"implementation={stand.root / 'implementation.json'}",
               "--input", f"previous_gate={stand.root / 'gate.json'}")
    preview = stand.call("project", "questionnaire", *options, "--prepare")
    started = stand.call("project", "start", *options, "--expected-launch-digest", preview["review_digest"])
    rid = started["run_id"]
    stand.runs.append(rid)
    stand.call("run", "drive", rid)
    task = stand.task(rid)
    if case == "missing-commit":
        assert task is None and stand.state(rid)["run"]["outcome"] == "rejected"
        stand.stop(rid)
        return
    assert task and input_value(task, "previous_gate") == previous_gate
    if package == "aif-profiled":
        assert task["model_profile"]["requested"] == "careful-review"
    candidate = input_value(task, "candidate")
    assert candidate["head_commit"] == fixed and candidate["base_commit"] == implementation["base_commit"]
    assert host.git_out(task["repository_workspace"], "rev-parse", "HEAD") != fixed
    assert candidate["head_tree"] == host.git_out(stand.repo, "rev-parse", fixed + "^{tree}")
    assert "+accepted repair" in candidate["patch"] and "later commit" not in candidate["patch"]
    if case == "clean":
        subject.write_text("uncommitted edit\n")
        (stand.repo / "untracked.txt").write_text("untracked change\n")
        assert input_value(task, "candidate") == candidate
        assert host.git_out(stand.repo, "cat-file", "blob", candidate["head_tree"] + ":change.txt") == "accepted repair"
        subject.write_text("later commit\n")
        (stand.repo / "untracked.txt").unlink()
    reported = dict(implementation)
    gate = {**host.GATE_PASSED, "gate": "review"}
    verdict, expected = "pass", "succeeded"
    if case == "wrong-commit":
        reported["head_commit"] = host.git_out(stand.repo, "rev-parse", "HEAD")
        expected = "rejected"
    elif case == "findings":
        gate = {**previous_gate, "findings": ["Still blocking"]}
        expected = "partial"
    elif case == "blocked":
        gate = {**host.GATE_BLOCKED, "gate": "review"}
        verdict, expected = "blocked", "partial"
    submit(stand.binary, stand.authority, rid, task, verdict, {"reviewed": reported, "gate": gate})
    stand.call("run", "drive", rid)
    state = stand.state(rid)["run"]
    assert (state["status"], state["outcome"]) == ("completed", expected)
    assert len(state["steps"]) == 2 and stand.task(rid) is None
    if expected == "rejected":
        assert not state["output_artifacts"]
    else:
        for port, value in (("implementation", implementation), ("gate", gate)):
            ref = state["output_artifacts"][port]
            write(stand.root / "ref.json", ref)
            output = stand.root / f"{case}-{port}.json"
            stand.call("artifact", "export", "--ref", stand.root / "ref.json", "--output", output)
            assert json.loads(output.read_bytes()) == value
    stand.stop(rid)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True, type=Path)
    parser.add_argument("--case", choices=("boundary", "review", "all"), default="all")
    args = parser.parse_args()
    if args.case in ("boundary", "all"):
        for rounds in (1, 2):
            data = boundary(args.binary.resolve(), rounds)
            print(f"Ordinary Classic: {rounds} round(s), comparison {data['comparison']['status']}")
        boundary(args.binary.resolve(), blocked=True)
        print("An unavailable review with no accepted fix produces no question data")
    if args.case in ("review", "all"):
        exact_review(args.binary.resolve(), "aif-classic")
        print("Exact commit: clean, findings, blocked, wrong SHA and missing SHA passed")
        exact_review(args.binary.resolve(), "aif-profiled")
        print("Profiled: public import and careful-review passed")
