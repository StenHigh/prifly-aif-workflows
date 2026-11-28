#!/usr/bin/env python3
"""Exercise Classic's epic review and resource waits through released Core."""

import argparse
import json
from pathlib import Path
import shutil
import sys

from shipping_task_limit import Stand, submit_plan, write
from readability_compare import input_value, submit
import run_check as host
import verify


EXAMPLE = verify.ROOT / "examples/classic-epic"


class EpicStand(Stand):
    def __init__(self, binary):
        super().__init__(binary, "aif-classic")
        self.coordinator = None
        self.command_number = 0
        self.started = {}

    def project(self, *args):
        return self.call("project", *args, "--repository", self.repo)

    def configure(self, *, commit=True):
        workflows = self.folder.parent
        shutil.copytree(EXAMPLE / "epic-classic", workflows / "epic-classic")
        shutil.copytree(EXAMPLE / "coordinator", workflows / "epic-coordinator")
        shutil.copytree(self.folder / "decisions", workflows / "epic-classic/decisions")
        shutil.copyfile(EXAMPLE / "project.yaml", self.repo / ".prifly/project.yaml")
        (self.folder / "extend.yaml").write_text("authoring: prifly-extension/5\nexclude: [improve]\n")
        if commit:
            self.commit()
        self.call("capacity", "set", "--capacity", "4", "--reason", "Two independent task Runs")

    def open(self):
        _, documents = verify.compile_package(self.binary, self.authority, self.repo, "epic-classic",
                                              self.root / "compiled", host="codex-app")
        batch = documents["aif:workflow/review-batch"]["definition"]["stages"]
        series = documents["aif:workflow/review-series"]["definition"]["stages"]
        assert batch["more-series"]["max_iterations"] == 7
        assert series["round"]["max_iterations"] == 3
        root = documents["aif-epic-example:workflow/classic"]
        schema = root["outputs"]["implementation"]["schema_ref"]
        ticket = self.root / "ticket.json"
        write(ticket, {"status": "pending"})
        self.coordinator = self.project("start", "--launch", "epic-coordinator", "--host", "codex-app",
                                        "--input", f"ticket={ticket}")["run_id"]
        self.runs.append(self.coordinator)
        graph = self.root / "graph.json"
        tasks = [
            {"id": identity, "description": f"Probe {identity}", "depends_on": dependencies,
             "launches": ["epic-classic"], "inputs": {"task": {"value": {
                 "title": f"Probe {identity}", "description": "Add and review a greeting."}}},
             "result": {"output": "implementation", "schema": schema, "verifier": self.verifier}}
            for identity, dependencies in (("B", []), ("C", []), ("D", ["B", "C"]))
        ]
        write(graph, {"schema_version": "epic-plan/1", "orchestrator_run_id": self.coordinator,
                      "completion_stage": "wait", "approved_by": "operator", "host": "codex-app",
                      "answerers": ["operator"], "parallelism": 2, "tasks": tasks})
        self.project("epic", "open", "--file", graph, "--command-id", "probe:open")

    def view(self):
        return self.project("epic", "show", "--run", self.coordinator)

    def node(self, identity):
        return next(task for task in self.view()["tasks"] if task["definition"]["id"] == identity)

    def command(self, identity, action, **values):
        self.command_number += 1
        file = self.root / "command.json"
        write(file, {"schema_version": "epic-command/1", "orchestrator_run_id": self.coordinator,
                     "task_id": identity, "command_id": f"probe:{self.command_number}", "action": action,
                     "expected_version": self.view()["version"], **values})
        return self.project("epic", "command", "--file", file)

    def tick(self):
        return self.project("epic", "host", "--run", self.coordinator)

    verifier = "fixture"

    def chat(self, identity):
        operation = f"probe:chat:{identity}"
        chat = f"fixture:{identity}"
        self.command(identity, "open-chat", operation_id=operation)
        self.command(identity, "chat-created", operation_id=operation, chat_id=chat)
        return chat

    def launch(self, identity, workspace_commit=None):
        chat = self.chat(identity)
        args = ("--launch", "epic-classic", "--host", "codex-app", "--workspace", "worktree",
                "--epic-run", self.coordinator, "--epic-task", identity, "--epic-chat", chat,
                "--package-profile", "fast", "--decision-policy", "attended",
                "--preflight-answer", "plan_tests=true", "--preflight-answer", 'gate_warnings="ignore"',
                "--preflight-answer", 'gate_checks=""', "--preflight-answer", 'plan_constraints=""',
                "--preflight-answer", 'roadmap_linkage="skip"')
        if workspace_commit is not None:
            args += ("--workspace-commit", workspace_commit)
        review = self.project("questionnaire", "--prepare", *args)["review_digest"]
        started = self.project("start", *args, "--expected-launch-digest", review,
                               "--command-id", f"probe:launch:{identity}")
        self.started[identity] = started
        self.runs.append(started["run_id"])
        return started["run_id"]

    def task(self, run_id):
        tasks = self.call("session", "task", "--run", run_id, "--all")["tasks"]
        return tasks[0] if tasks else None

    def next_task(self, run_id):
        self.tick()
        return self.task(run_id)

    def choose(self, identity, run_id, task, choice):
        args = ("--run", run_id, "--attempt", task["attempt_id"])
        if task.get("take_command"):
            self.call("session", "take", *args)
            task = self.call("session", "task", *args)
        self.call("run", "decision", run_id, "request", "--attempt", task["attempt_id"],
                  "--envelope-digest", task["envelope_digest"], "--decision", "continue_epic_review",
                  "--expected-run-version", task["run_version"], "--yield-execution")
        waiting = self.node(identity)
        assert waiting["status"] == "waiting_human" and waiting["state"]["run_id"] == run_id, waiting
        digest = waiting["pending_decision_digest"]
        self.deliver(identity, waiting, choice)
        task = self.next_task(run_id)
        assert task["decision_context"]["continue_epic_review"] == choice, task
        if task.get("take_command"):
            self.call("session", "take", *args)
            task = self.call("session", "task", *args)
        template = self.call("session", "submit", "--template", *args)
        template["result"].update(verdict="pass" if choice == "yes" else "fail",
                                  summary="Apply operator's current review decision", outputs={})
        template["answered_questions"] = [{"question": "Run another series of up to three review rounds",
                                           "answer": choice, "basis": "decision",
                                           "decision_id": "continue_epic_review"}]
        file = self.root / "answer.json"
        write(file, template)
        self.call("session", "submit", "--file", file)
        return digest

    def deliver(self, identity, waiting, choice):
        digest = waiting["pending_decision_digest"]
        file = self.root / "answer.json"
        write(file, {"schema_version": "epic-answer/1", "orchestrator_run_id": self.coordinator,
                     "task_id": identity, "host": "codex-app", "chat_id": waiting["state"]["chat"]["id"],
                     "participant": "operator", "message_id": "fixture:" + digest[7:],
                     "decision": {"schema_version": "decision-answer/1", "run_id": waiting["state"]["run_id"],
                                  "decision_id": "continue_epic_review", "request_digest": digest,
                                  "definition_digest": waiting["pending_decision"]["definition_digest"],
                                  "expected_run_version": waiting["run_version"], "value": choice}})
        self.project("epic", "answer", "--file", file)

    def reply(self, run_id, task, review_round, clean):
        role = task["skill_refs"][0]["id"].rsplit("/", 1)[-1]
        if role == "aif-plan-bridge":
            host.answer(task, "pass")
            submit_plan(self, run_id, task, ".ai-factory/PLAN.md")
            return
        if role == "aif-review-challenge-bridge":
            implementation = input_value(task, "implementation")
            verdict, values = "pass", {"challenge": {
                "base_commit": implementation["base_commit"], "head_commit": implementation["head_commit"],
                "findings": [], "checked": ["Fixture change"]}}
        elif role == "aif-review-bridge":
            gate = {**host.GATE_PASSED, "gate": "review"}
            if not clean:
                gate.update(status="failed", blocking=True, findings=[f"Finding in round {review_round}"],
                            suggested_next="/aif-fix")
            verdict, values = "pass", {"gate": gate}
        elif role in ("aif-fix-bridge", "aif-commit-bridge"):
            implementation = input_value(task, "implementation")
            if role == "aif-fix-bridge":
                repository = Path(task["repository_workspace"])
                (repository / "hello.txt").write_text(f"Repair {review_round}\n")
                verify.git("-C", repository, "add", "hello.txt")
                verify.git("-C", repository, "commit", "-qm", f"Repair {review_round}")
                implementation["head_commit"] = host.git_out(repository, "rev-parse", "HEAD")
            verdict, values = "pass", {"implementation": implementation}
        else:
            _, verdict, values = host.answer(task, "pass")
            assert verdict is not None, role
        submit(self.binary, self.authority, run_id, task, verdict, values)


def boundary(stand, run_id):
    for _ in range(8):
        task = stand.next_task(run_id)
        if task is None:
            return None
        if task["skill_refs"][0]["id"].endswith("/aif-implement-bridge"):
            return task
        stand.reply(run_id, task, 0, False)
    raise AssertionError("Expected implement handoff")


def review(stand, identity, run_id, choices, clean_at=7):
    rounds, requests = 0, []
    for _ in range(28):
        task = stand.next_task(run_id)
        if task is None:
            break
        role = task["skill_refs"][0]["id"].rsplit("/", 1)[-1]
        if role == "continue-review":
            assert rounds == 3 * (len(requests) + 1), rounds
            requests.append(stand.choose(identity, run_id, task, choices[len(requests)]))
            continue
        if role == "aif-review-bridge":
            rounds += 1
        stand.reply(run_id, task, rounds, clean=rounds == clean_at)
    else:
        raise AssertionError("Review did not reach a terminal stage")
    state = stand.state(run_id)["run"]
    assert len(set(requests)) == len(requests) == len(choices), requests
    declined = choices and choices[-1] == "no"
    assert state["outcome"] == ("partial" if declined else "succeeded"), state["status"]
    assert rounds == (3 * len(choices) if declined else clean_at), rounds
    assert stand.node(identity)["state"]["run_id"] == run_id
    return {"run_id": run_id, "outcome": state["outcome"], "rounds": rounds, "requests": requests}


def check(binary, choices):
    stand = EpicStand(binary)
    try:
        stand.configure()
        stand.open()
        b_run = stand.launch("B")
        c_run = stand.launch("C")
        b_implement = boundary(stand, b_run)
        assert b_implement is not None
        assert boundary(stand, c_run) is None
        waiting = stand.node("C")
        assert waiting["status"] == "waiting_resource" and waiting["state"]["run_id"] == c_run, waiting
        stand.reply(b_run, b_implement, 0, False)
        resumed = boundary(stand, c_run)
        assert resumed["run_id"] == c_run and stand.node("C")["state"]["chat"] == waiting["state"]["chat"]
        stand.reply(c_run, resumed, 0, False)
        result = review(stand, "C", c_run, choices)
        assert stand.node("D")["blocked_by"] == ["B", "C"]
        return {**result, "same_run_after_resource_wait": True, "dependent_still_blocked": True}
    finally:
        stand.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True, type=Path)
    parser.add_argument("--decline", action="store_true")
    args = parser.parse_args()
    print(json.dumps(check(args.binary.resolve(strict=True), ("yes", "no" if args.decline else "yes"))))
