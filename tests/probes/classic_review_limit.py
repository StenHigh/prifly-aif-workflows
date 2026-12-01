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


DECISION = "review_repaired_commit"


def redeliver(stand, run_id, answer):
    before = stand.state(run_id)
    response = subprocess.run([str(stand.binary), "--json", "--project", str(stand.authority), *map(str, answer)],
                              env=verify.cli_environment(), capture_output=True, text=True, timeout=30)
    if response.returncode:
        assert json.loads(response.stderr)["code"] in ("invalid_usage", "decision_conflict"), response.stderr
    assert stand.state(run_id) == before


def deliver(stand, run_id, task, allow, *, previous=None):
    """Take a new delivery in each CLI process, including after the owner has parked the Run."""
    args = ("--run", run_id, "--attempt", task["attempt_id"])
    stand.call("session", "take", *args)
    task = stand.call("session", "task", *args)
    stand.call("run", "decision", run_id, "request", "--attempt", task["attempt_id"],
               "--envelope-digest", task["envelope_digest"], "--decision", DECISION,
               "--expected-run-version", task["run_version"], "--yield-execution")
    ledger = stand.call("run", "decisions", run_id)
    pending = ledger["pending"]
    assert pending["attempt_id"] == task["attempt_id"] and pending["decision_id"] == DECISION
    assert stand.call("run", "next", run_id)["action"] == "waiting_decision"
    if previous:
        assert ledger["pending_request_digest"] != previous[previous.index("--request-digest") + 1]
        stale_target = list(previous)
        stale_target[stale_target.index("--expected-run-version") + 1] = ledger["run_version"]
        redeliver(stand, run_id, stale_target)
        assert stand.call("run", "decisions", run_id) == ledger
    answer = ("run", "decision", run_id, "answer", "--decision", DECISION,
              "--request-digest", ledger["pending_request_digest"], "--expected-run-version", ledger["run_version"],
              "--value", json.dumps(allow))
    stand.call(*answer)
    redeliver(stand, run_id, answer)
    stand.call("run", "drive", run_id)
    renewed = stand.call("session", "task", *args)
    assert renewed["decision_context"][DECISION] is allow
    if renewed.get("take_command"):
        stand.call("session", "take", *args)
    report = stand.call("session", "submit", "--template", *args)
    summary = input_value(renewed, "question").splitlines()[0] if allow else "Остановил владелец"
    report["result"].update(verdict="pass", summary=summary, outputs={})
    report["answered_questions"] = [{"question": "Проверить исправленный коммит ещё раз?", "answer": json.dumps(allow),
                                     "basis": "decision", "decision_id": DECISION}]
    if renewed.get("model_profile"):
        report["model_profile"] = {"outcome": "unavailable", "reason": "Scripted acceptance"}
    write(stand.root / "answer.json", report)
    stand.call("session", "submit", "--file", stand.root / "answer.json")
    return answer


def present(stand, run_id, task):
    script = verify.ROOT / "tools/review_limit.py"
    cmd = [sys.executable, "-B", str(script), "--binary", str(stand.binary), "--project", str(stand.authority), "--run", run_id]
    env = verify.cli_environment()
    evidence = json.loads(subprocess.check_output(cmd, env=env))
    question = subprocess.check_output([*cmd, "--text"], env=env, text=True).strip()
    assert input_value(task, "implementation") == evidence["implementation"]
    assert input_value(task, "previous_gate") == evidence["previous_review"]["gate"]
    assert input_value(task, "round_limit") == evidence["round"] == evidence["limit"]
    assert evidence["implementation"]["head_commit"] in question and evidence["last_fix"]["summary"] in question
    assert all(text in question for text in evidence["previous_review"]["gate"]["findings"])
    submit(stand.binary, stand.authority, run_id, task, "pass", {"question": question})
    stand.call("run", "drive", run_id)
    ask = stand.task(run_id)
    assert ask["skill_refs"][0]["id"].endswith("/review-limit-choice") and input_value(ask, "question") == question
    return evidence, ask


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
            if role == "review-limit-report":
                break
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
        assert state["interaction_mode"] == "with_human" and task and role == "review-limit-report"
        assert len(reviews) == len(fixes) == rounds and fixes[-1] != reviews[-1]
        if case == "standing-answer":
            refusal = subprocess.run([sys.executable, "-B", str(verify.ROOT / "tools/review_limit.py"), "--binary", str(binary),
                                      "--project", str(stand.authority), "--run", run_id, "--text"],
                                     env=verify.cli_environment(), capture_output=True, text=True)
            assert refusal.returncode and "fresh owner answer" in refusal.stderr and not refusal.stdout
            submit(binary, stand.authority, run_id, task, "no_work", {})
            stand.call("run", "drive", run_id)
            result = stand.state(run_id)["run"]
            assert result["outcome"] == "partial" and not any(a["stage_id"] == "ask" for a in result["activations"].values())
            return
        evidence, ask = present(stand, run_id, task)
        assert evidence["run_id"] == run_id and evidence["round"] == evidence["limit"] == rounds
        assert evidence["previous_review"]["gate"] == gate
        assert evidence["last_fix"]["summary"] == "Synthetic readability probe"
        comparison = evidence["comparison"]
        if rounds == 1:
            assert comparison["status"] == "unavailable" and comparison["reason"] == "first_round"
        else:
            assert comparison["repeated"] == ["Repeated finding"]
            assert comparison["new"] == [f"Finding in round {rounds}"]
        assert evidence["implementation"]["head_commit"] in evidence["question"]
        assert evidence["reviewed_commit"] == reviews[-1] and evidence["implementation"]["head_commit"] == fixes[-1]
        if case == "unknown":
            submit(binary, stand.authority, run_id, ask, "pass", {})
        else:
            answer = deliver(stand, run_id, ask, case != "stop")
        stand.call("run", "drive", run_id)
        if case in ("clean", "findings", "repair-clean"):
            check = stand.task(run_id)
            assert check["skill_refs"][0]["id"].endswith("/review-commit")
            assert input_value(check, "previous_gate") == gate and input_value(check, "implementation") == evidence["implementation"]
            assert host.git_out(check["repository_workspace"], "cat-file", "-t", fixes[-1]) == "commit"
            fresh = {**host.GATE_PASSED, "gate": "review"}
            if case in ("findings", "repair-clean"):
                fresh = {**gate, "findings": ["Repeated finding", "New exact finding"]}
            submit(binary, stand.authority, run_id, check, "pass", {"reviewed": evidence["implementation"], "gate": fresh})
            stand.call("run", "drive", run_id)
            following = stand.task(run_id)
            if case == "clean":
                assert following["skill_refs"][0]["id"].endswith("/aif-commit-bridge")
                assert input_value(following, "implementation")["head_commit"] == fixes[-1]
                stand.reply(run_id, following, rounds, clean=True)
            else:
                next_role = following["skill_refs"][0]["id"].rsplit("/", 1)[-1]
                assert next_role == "aif-fix-bridge", (
                    f"Expected a repair of {fixes[-1]} before asking again, got {next_role}"
                )
                assert input_value(following, "implementation") == evidence["implementation"]
                assert input_value(following, "gate") == fresh
                stand.reply(run_id, following, rounds + 1, clean=False)
                repaired = host.git_out(following["repository_workspace"], "rev-parse", "HEAD")
                assert repaired != fixes[-1]
                stand.call("run", "drive", run_id)
                next_evidence, ask_again = present(stand, run_id, stand.task(run_id))
                assert next_evidence["implementation"]["head_commit"] == repaired
                assert next_evidence["reviewed_commit"] == fixes[-1]
                assert next_evidence["extra_reviews"] == 1 and next_evidence["previous_review"]["gate"] == fresh
                assert next_evidence["comparison"]["repeated"] == ["Repeated finding"]
                assert next_evidence["comparison"]["new"] == ["New exact finding"]
                deliver(stand, run_id, ask_again, case == "repair-clean", previous=answer)
                if case == "repair-clean":
                    stand.call("run", "drive", run_id)
                    review = stand.task(run_id)
                    assert review["skill_refs"][0]["id"].endswith("/review-commit")
                    latest = input_value(review, "implementation")
                    assert latest == next_evidence["implementation"]
                    assert input_value(review, "previous_gate") == fresh
                    submit(binary, stand.authority, run_id, review, "pass",
                           {"reviewed": latest, "gate": {**host.GATE_PASSED, "gate": "review"}})
                    stand.call("run", "drive", run_id)
                    commit = stand.task(run_id)
                    assert commit["skill_refs"][0]["id"].endswith("/aif-commit-bridge")
                    assert input_value(commit, "implementation") == latest
                    stand.reply(run_id, commit, rounds + 1, clean=True)
            stand.call("run", "drive", run_id)
        final = stand.state(run_id)
        result = final["run"]
        assert result["status"] == "completed" and result["outcome"] == ("succeeded" if case in ("clean", "repair-clean") else "partial")
        stages = [a["stage_id"] for a in result["activations"].values()]
        assert stages.count("commit") == stages.count("done") == int(case in ("clean", "repair-clean"))
        assert ("owner-stopped" in stages) == (case in ("stop", "findings"))
        assert ("stop_reason" in result["output_artifacts"]) == (case in ("stop", "findings"))
        assert stages.count("fix") == rounds + int(case in ("findings", "repair-clean"))
        if case in ("stop", "findings"):
            gate_evidence = next_evidence if case == "findings" else evidence
            assert result["output_artifacts"]["gate"] == gate_evidence["previous_review"]["output"]
            reason_ref = stand.root / "stop-reason-ref.json"
            reason = stand.root / "stop-reason.json"
            write(reason_ref, result["output_artifacts"]["stop_reason"])
            stand.call("artifact", "export", "--ref", reason_ref, "--output", reason)
            assert json.loads(reason.read_bytes()) == "Остановил владелец"
            assert any((attempt.get("accepted") or {}).get("summary") == "Остановил владелец" for attempt in result["attempts"].values())
        checks = [s for s in result["steps"].values() if s["definition_ref"]["id"].endswith("/review-commit")]
        assert sum(len(s["attempt_ids"]) for s in checks) == {"clean": 1, "findings": 1, "repair-clean": 2}.get(case, 0)
        records = [r for r in stand.call("run", "decisions", run_id)["records"] if r["definition_id"] == DECISION and r["status"] == "answered"]
        assert [r["value"] for r in records] == {"unknown": [], "stop": [False], "findings": [True, False], "clean": [True], "repair-clean": [True, True]}[case]
        choices = []
        after = 0
        while True:
            page = stand.call("run", "events", run_id, "--after", after, "--limit", 1000)
            for event in page["view"]["events"]:
                choice = event["data"]
                if (event["type"] == "stage.choice_decided" and choice.get("schema_version") == "choice-decision/2"
                        and choice["stage_id"] == "choose" and choice["workflow_ref"]["id"] == "aif:workflow/owner-review"):
                    choices.append(choice)
            if not page["view"]["more"]:
                break
            after = page["next_after"]
        expected_routes = ["on_unknown"] if case == "unknown" else ["branch" if r["value"] else "default" for r in records]
        assert [c["route"] for c in choices] == expected_routes, (case, [c["route"] for c in choices], expected_routes)
        for choice, record in zip(choices, records):
            assert choice["inputs"][0]["decision"]["attempt_id"] == record["attempt_id"]
        if case != "unknown":
            redeliver(stand, run_id, answer)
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
        for case, rounds in (("clean", 1), ("findings", 2), ("repair-clean", 1), ("stop", 1), ("unknown", 1), ("blocked", 1), ("unchanged", 1), ("standing-answer", 1)):
            boundary(args.binary.resolve(), rounds, case=case)
            print(f"Classic: {case} after {rounds} round(s)", flush=True)
    if args.case in ("review", "all"):
        exact_review(args.binary.resolve())
        print("Exact commit: clean, findings, blocked, wrong SHA and missing SHA passed")
