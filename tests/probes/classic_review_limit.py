#!/usr/bin/env python3
"""Exercise the ordinary Classic review limit with released Core and real Git commits."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import subprocess
import sys

from classic_epic import EpicStand
from readability_compare import input_value, submit
from shipping_task_limit import verify, write
import run_check as host


DECISION = "review_repaired_commit"


def send_answer(stand, answer):
    response = subprocess.run([str(stand.binary), "--json", "--project", str(stand.authority), *map(str, answer)],
                              env=verify.cli_environment(), capture_output=True, text=True, timeout=30)
    if response.returncode:
        assert json.loads(response.stderr)["code"] in ("invalid_usage", "decision_conflict"), response.stderr
        return False
    document = json.loads(response.stdout)
    assert not (document.get("receipt") or {}).get("rejection"), document
    return True


def redeliver(stand, run_id, answer):
    before = stand.state(run_id)
    send_answer(stand, answer)
    assert stand.state(run_id) == before


def owner_question(stand, run_id):
    ledger = stand.call("run", "decisions", run_id)
    pending = ledger["pending"]
    assert pending["decision_id"] == DECISION and not pending.get("attempt_id")
    assert stand.call("run", "next", run_id)["action"] == "waiting_decision"
    script = verify.ROOT / "tools/review_limit.py"
    cmd = [sys.executable, "-B", str(script), "--binary", str(stand.binary),
           "--project", str(stand.authority), "--run", run_id]
    evidence = json.loads(subprocess.check_output(cmd, env=verify.cli_environment()))
    label = pending["owner_target"]["target_label"]
    assert evidence["implementation"]["head_commit"] == label
    assert pending["owner_target"]["report_ref"] == evidence["previous_review"]["output"]
    return ledger, evidence


def answer_question(stand, run_id, ledger, allow, previous):
    if previous:
        stale = list(previous)
        stale[stale.index("--expected-run-version") + 1] = ledger["run_version"]
        redeliver(stand, run_id, stale)
    command = ("run", "decision", run_id, "answer", "--decision", DECISION,
               "--request-digest", ledger["pending_request_digest"],
               "--expected-run-version", ledger["run_version"], "--value", json.dumps(allow))
    with ThreadPoolExecutor(max_workers=2) as pool:
        deliveries = [pool.submit(send_answer, stand, command) for _ in range(2)]
        accepted = [delivery.result() for delivery in deliveries]
    assert any(accepted), "Both deliveries were refused for the current owner request"
    redeliver(stand, run_id, command)
    stand.call("run", "drive", run_id)
    return command


def boundary(binary, rounds=1, *, case="clean"):
    # EpicStand only enables Epic when configure() is called. Use its ordinary Classic launch here.
    stand = EpicStand(binary)
    try:
        install_example(stand)
        example = verify.ROOT / "examples/review-limit/ordinary-extend.yaml"
        (stand.folder / "extend.yaml").write_text(example.read_text().replace("review_round_limit: 1", f"review_round_limit: {rounds}"))
        stand.commit()
        task_file, _ = stand.taskfile(32)
        if case == "standing-answer":
            options = stand.options(task_file) + ("--runtime-answer", DECISION + "=true")
            preview = stand.call("project", "questionnaire", *options, "--prepare")
            run_id = stand.call("project", "start", *options, "--expected-launch-digest", preview["review_digest"])["run_id"]
            stand.runs.append(run_id)
        else:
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
                if case == "blocked":
                    submit(binary, stand.authority, run_id, task, "blocked", {"gate": {**host.GATE_BLOCKED, "gate": "review"}})
                    continue
                findings = ["Repeated finding", f"Finding in round {len(reviews)}"]
                gate = {**host.GATE_PASSED, "gate": "review", "blocking": True, "status": "failed",
                        "suggested_next": "/aif-fix", "findings": findings}
                submit(binary, stand.authority, run_id, task, "pass", {"gate": gate})
                continue
            if role == "aif-fix-bridge" and case == "unchanged":
                submit(binary, stand.authority, run_id, task, "pass", {"implementation": input_value(task, "implementation")})
                continue
            stand.reply(run_id, task, len(reviews), clean=False)
            if role == "aif-fix-bridge":
                fixes.append(host.git_out(task["repository_workspace"], "rev-parse", "HEAD"))
        else:
            raise AssertionError("Classic did not finish its ordinary review rounds")
        state = stand.state(run_id)["run"]
        if case in ("blocked", "unchanged"):
            assert (state["status"], state["outcome"]) == ("completed", "partial")
            assert stand.call("run", "decisions", run_id)["pending"] is None
            assert len(reviews) == 1 and not fixes
            command = [sys.executable, "-B", str(verify.ROOT / "tools/review_limit.py"),
                       "--binary", str(binary), "--project", str(stand.authority), "--run", run_id]
            refused = subprocess.run(command, env=verify.cli_environment(), capture_output=True, text=True)
            reason = "ordinary review limit" if case == "blocked" else "already reviewed commit"
            assert refused.returncode and reason in refused.stderr and not refused.stdout
            assert stand.state(run_id)["run"] == state
            return
        assert state["interaction_mode"] == "with_human" and task is None
        assert len(reviews) == len(fixes) == rounds and fixes[-1] != reviews[-1]
        allowed_reviews = {"clean": 1, "repair-clean": 2, "findings": 1, "stop": 0,
                           "standing-answer": 0, "wrong-report": 2, "ninth": 9}[case]
        previous = None
        accepted = []
        while True:
            ledger, evidence = owner_question(stand, run_id)
            implementation = evidence["implementation"]
            assert implementation["head_commit"] == fixes[-1] and evidence["reviewed_commit"] == reviews[-1]
            assert evidence["previous_review"]["gate"] == gate and evidence["extra_reviews"] == len(accepted)
            allow = len(accepted) < allowed_reviews
            previous = answer_question(stand, run_id, ledger, allow, previous)
            if not allow:
                break
            check = stand.task(run_id)
            assert check["skill_refs"][0]["id"].endswith("/review-commit")
            assert input_value(check, "implementation") == implementation and input_value(check, "previous_gate") == gate
            accepted.append(check["attempt_id"])
            reviews.append(implementation["head_commit"])
            clean = case not in ("findings", "ninth") and len(accepted) == allowed_reviews
            if clean:
                gate = {**host.GATE_PASSED, "gate": "review"}
            else:
                gate = {**gate, "findings": ["Repeated finding", f"Exact finding {len(accepted)}"]}
            reviewed = dict(implementation)
            if case == "wrong-report" and clean:
                reviewed["head_commit"] = reviews[-2]
            submit(binary, stand.authority, run_id, check, "pass", {"reviewed": reviewed, "gate": gate})
            stand.call("run", "drive", run_id)
            following = stand.task(run_id)
            if case == "wrong-report" and clean:
                assert following is None
                break
            if clean:
                assert following["skill_refs"][0]["id"].endswith("/aif-commit-bridge")
                assert input_value(following, "implementation") == implementation
                stand.reply(run_id, following, len(reviews), clean=True)
                stand.call("run", "drive", run_id)
                break
            assert following["skill_refs"][0]["id"].endswith("/aif-fix-bridge")
            assert input_value(following, "implementation") == implementation and input_value(following, "gate") == gate
            stand.reply(run_id, following, len(reviews), clean=False)
            fixes.append(host.git_out(following["repository_workspace"], "rev-parse", "HEAD"))
            assert fixes[-1] != implementation["head_commit"]
            stand.call("run", "drive", run_id)
        result = stand.state(run_id)["run"]
        succeeded = case in ("clean", "repair-clean")
        assert result["status"] == "completed" and result["outcome"] == ("succeeded" if succeeded else "partial")
        stages = [a["stage_id"] for a in result["activations"].values()]
        assert stages.count("commit") == stages.count("done") == int(succeeded)
        stopped = case in ("stop", "findings", "ninth", "standing-answer")
        assert ("owner-stopped" in stages) == stopped
        assert ("stop_reason" in result["output_artifacts"]) == stopped
        if stopped:
            assert result["output_artifacts"]["gate"] == evidence["previous_review"]["output"]
            reason_ref = stand.root / "stop-reason-ref.json"
            reason = stand.root / "stop-reason.json"
            write(reason_ref, result["output_artifacts"]["stop_reason"])
            stand.call("artifact", "export", "--ref", reason_ref, "--output", reason)
            assert json.loads(reason.read_bytes()) == "Остановил владелец"
        records = [r for r in result["decision_ledger"] if r.get("owner_target") and r["definition_id"] == DECISION]
        assert result["id"] == run_id
        assert [r["value"] for r in records] == [True] * allowed_reviews + ([False] if stopped else [])
        assert [r["authorized_attempt_id"] for r in records if r["value"]] == accepted
        review_steps = [step for step in result["steps"].values() if step["definition_ref"]["id"] == "aif:step/review-commit"]
        attempts = [attempt_id for step in review_steps for attempt_id in step["attempt_ids"]]
        assert sorted(attempts) == sorted(accepted)
        assert len(set(attempts)) == allowed_reviews
        assert stand.call("run", "decisions", run_id)["pending"] is None
        print(f"Classic {case}: {run_id}, {len(accepted)} authorized reviews", flush=True)
        return evidence
    finally:
        stand.close()


def install_example(stand):
    example = verify.ROOT / "examples/review-limit"
    shutil.copytree(example / "review-commit", stand.folder.parent / "review-commit")
    project = stand.repo / ".prifly/project.yaml"
    shutil.copyfile(example / "project.yaml", project)


def exact_review(binary):
    stand = EpicStand(binary)
    try:
        install_example(stand)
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
        cases = ("clean", "findings", "blocked", "wrong-commit", "missing-commit")
        for case in cases:
            check_one_review(stand, case, implementation, gate, subject)
    finally:
        stand.close()


def check_one_review(stand, case, implementation, previous_gate, subject):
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
        for case, rounds in (("clean", 1), ("findings", 2), ("repair-clean", 8), ("stop", 1), ("wrong-report", 1), ("ninth", 1), ("blocked", 1), ("unchanged", 1), ("standing-answer", 1)):
            boundary(args.binary.resolve(), rounds, case=case)
            print(f"Classic: {case} after {rounds} round(s)", flush=True)
    if args.case in ("review", "all"):
        exact_review(args.binary.resolve())
        print("Exact commit: clean, findings, blocked, wrong SHA and missing SHA passed")
