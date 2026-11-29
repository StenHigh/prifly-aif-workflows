#!/usr/bin/env python3
"""Verify, serialize, and confirm GitLab merges for the Classic epic pilot."""

import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
from urllib.parse import quote


WORKFLOW = "aif-epic-example:workflow/classic"


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def command(args, *, payload=None):
    return subprocess.run(args, input=payload, check=True, text=True, stdout=subprocess.PIPE,
                          timeout=90).stdout


class GitLabEpic:
    def __init__(self, binary, authority, repository, project, target, coordinator, journal):
        self.binary, self.authority, self.repository = binary, authority, repository
        self.project, self.target, self.coordinator = project, target, coordinator
        self.journal = journal

    def core(self, *args):
        result = json.loads(command([self.binary, "--project", self.authority, "--json", *args]))
        require(not (result.get("rejection") or (result.get("receipt") or {}).get("rejection")),
                "Core refused the epic command")
        return result

    def view(self):
        return self.core("project", "epic", "show", "--run", self.coordinator,
                         "--repository", self.repository)

    def git(self, *args):
        return command(["git", "-C", self.repository, *args]).strip()

    def api(self, resource="", *, method="GET", payload=None):
        endpoint = f"projects/{self.project}" + (f"/{resource}" if resource else "")
        args = ["glab", "api", "--hostname", "gitlab.com", "--method", method, endpoint]
        if payload is not None:
            args.extend(("--input", "-"))
        return json.loads(command(args, payload=None if payload is None else json.dumps(payload)))

    def artifact(self, ref):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "ref.json").write_text(json.dumps(ref))
            self.core("artifact", "export", "--ref", path / "ref.json", "--output", path / "data.json")
            return json.loads((path / "data.json").read_bytes())

    def review(self, run_id):
        run = self.core("run", "status", run_id)["run"]
        require(run["outcome"] == "succeeded" and run["workflow_ref"]["id"] == WORKFLOW,
                "The current task must succeed through the approved Classic epic workflow")
        result = run["output_artifacts"]["implementation"]
        implementation = self.artifact(result)
        attempts = [attempt for attempt in run["attempts"].values()
                    if run["steps"][attempt["step_instance_id"]]["definition_ref"]["id"] == "aif:step/review"]
        require(attempts, "Classic review is required")
        attempt = max(attempts, key=lambda entry: entry["admitted_run_version"])
        accepted = attempt.get("accepted") or {}
        require(accepted.get("verdict") == "pass", "The last Classic review must pass")
        gate = self.artifact(accepted["outputs"]["gate"])
        require(gate["gate"] == "review" and gate["status"] == "passed" and
                not gate["blocking"] and not gate["findings"], "The last Classic review has findings")
        inputs = attempt["context"]["inputs"]
        reviewed = self.artifact(inputs["implementation"]["ref"])
        challenge = self.artifact(inputs["challenge"]["ref"])
        head = implementation["head_commit"]
        require(reviewed["head_commit"] == challenge["head_commit"] == head,
                "The final implementation SHA must match the Classic review and its second reader")
        return result, head, accepted["outputs"]["gate"]

    def check_pipeline(self, mr, head, jobs):
        project = self.api()
        require(project["only_allow_merge_if_pipeline_succeeds"] and project["merge_method"] == "merge",
                "Enable required pipelines and merge commits for the pilot project")
        pipeline = mr.get("head_pipeline")
        require(pipeline and pipeline["sha"] == head and pipeline["status"] == "success",
                "The MR needs a successful pipeline for the reviewed SHA")
        pipeline_id = pipeline["id"]
        states = self.api(f"pipelines/{pipeline_id}/jobs?per_page=100")
        for name in jobs:
            named = [job for job in states if job["name"] == name]
            require(len(named) == 1 and named[0]["status"] == "success",
                    f"Required job {name} must succeed for this pipeline")
        return pipeline_id

    def target_sha(self):
        project = self.api()
        require(self.git("remote", "get-url", "origin") in
                (project["http_url_to_repo"], project["ssh_url_to_repo"]), "Origin must match the pinned GitLab project")
        tip = self.api(f"repository/branches/{quote(self.target, safe='')}")["commit"]["id"]
        self.git("fetch", "--no-tags", "origin", f"refs/heads/{self.target}")
        require(self.git("rev-parse", "FETCH_HEAD") == tip, "GitLab target moved during verification")
        return tip

    def read_mr(self, number, head, source):
        mr = self.api(f"merge_requests/{number}")
        require(mr["source_project_id"] == mr["target_project_id"] == self.project and
                mr["source_branch"] == source and mr["target_branch"] == self.target,
                "The MR must use the approved source, project and target")
        require(mr["sha"] == mr["diff_refs"]["head_sha"] == head, "The MR head differs from the reviewed SHA")
        return mr

    def save(self, path, operation):
        staging = path.with_suffix(".tmp")
        with staging.open("w") as file:
            json.dump(operation, file)
            file.flush()
            os.fsync(file.fileno())
        staging.replace(path)
        descriptor = os.open(path.parent, os.O_DIRECTORY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)

    def merge(self, identity, number, source, jobs, *, retry_pending=False):
        self.journal.mkdir(mode=0o700, parents=True, exist_ok=True)
        key = hashlib.sha256(f"{self.project}/{self.target}".encode()).hexdigest()
        path = self.journal / f"{key}.json"
        with (self.journal / f"{key}.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            return self.merge_locked(path, identity, number, source, jobs, retry_pending=retry_pending)

    def merge_locked(self, path, identity, number, source, jobs, *, retry_pending=False):
        view = self.view()
        require(view["status"] == "active", "The epic must be active before integration")
        task = next(task for task in view["tasks"] if task["definition"]["id"] == identity)
        run_id = task["state"]["run_id"]
        result, head, gate = self.review(run_id)
        prior = json.loads(path.read_text()) if path.exists() else {}
        key = {"task": identity, "run": run_id, "mr": number, "head": head, "epic": self.coordinator}
        pending = prior.get("status") == "pending"
        require(not pending or prior["key"] == key, "Reconcile the previous merge before another one")
        mr = self.read_mr(number, head, source)
        confirmation = task["state"].get("confirmation")
        if confirmation:
            evidence = confirmation["evidence"]
            require(confirmation["run_id"] == run_id and confirmation["result"] == result and
                    confirmation["verifier"] == "gitlab-merge" and evidence["project"] == self.project and
                    evidence["target"] == self.target and evidence["mr"] == number and evidence["reviewed_sha"] == head and
                    mr["state"] == "merged" and mr["merge_commit_sha"] == evidence["merge_sha"],
                    "The task already has a different confirmation")
            self.git("merge-base", "--is-ancestor", evidence["merge_sha"], self.target_sha())
            if pending:
                self.save(path, {**prior, "status": "confirmed", "evidence": evidence})
            return evidence
        if pending:
            require(prior["gate"] == gate and prior["jobs"] == jobs,
                    "The pending merge must use the recorded review gate and required jobs")
            operation = prior
        else:
            require(not retry_pending, "No journaled merge to retry")
        if not pending or mr["state"] != "merged":
            if pending:
                require(retry_pending and mr["state"] == "opened",
                        "The pending merge is unresolved. Check GitLab; an open MR can be retried with --retry-pending.")
            require(mr["state"] == "opened" and not mr["draft"] and not mr["has_conflicts"] and
                    mr["detailed_merge_status"] == "mergeable", "GitLab must mark the MR mergeable")
            self.target_sha()
            pipeline = self.check_pipeline(mr, head, jobs)
            operation = {"status": "pending", "key": key, "pipeline": pipeline, "jobs": jobs, "gate": gate}
            self.save(path, operation)
            # GitLab accepts a merge only for the reviewed head. Recovery keeps
            # the same journal lock, MR, target and SHA even if the first PUT
            # was accepted but its response did not arrive.
            self.api(f"merge_requests/{number}/merge", method="PUT",
                     payload={"sha": head, "should_remove_source_branch": False})
            mr = self.read_mr(number, head, source)
        merge_sha = mr.get("merge_commit_sha")
        require(mr["state"] == "merged" and merge_sha, "GitLab must report the recorded merge commit")
        tip = self.target_sha()
        self.git("merge-base", "--is-ancestor", head, merge_sha)
        self.git("merge-base", "--is-ancestor", merge_sha, tip)
        evidence = {"project": self.project, "target": self.target, "mr": number, "mr_url": mr["web_url"],
                    "reviewed_sha": head, "review_gate": operation["gate"], "pipeline": operation["pipeline"],
                    "required_jobs": operation["jobs"], "merge_sha": merge_sha, "observed_target_sha": tip}
        current = self.view()
        command_id = hashlib.sha256(json.dumps([key, current["version"]], sort_keys=True).encode()).hexdigest()
        receipt = {"schema_version": "epic-command/1", "action": "confirm",
                   "command_id": f"gitlab:{command_id}", "expected_version": current["version"], "task_id": identity,
                   "orchestrator_run_id": self.coordinator, "confirmation": {
                       "run_id": run_id, "result": result, "verifier": "gitlab-merge", "evidence": evidence}}
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "confirm.json"
            file.write_text(json.dumps(receipt))
            self.core("project", "epic", "command", "--repository", self.repository, "--file", file)
        self.save(path, {**operation, "status": "confirmed", "evidence": evidence})
        return evidence

    def dependent_commit(self, identity):
        view = self.view()
        tasks = {task["definition"]["id"]: task for task in view["tasks"]}
        node = tasks[identity]
        require(not node.get("blocked_by"), "Core still blocks the dependent task")
        tip = self.target_sha()
        dependencies = node["definition"]["depends_on"]
        require(dependencies, "A dependent launch needs at least one confirmed merge")
        for dependency in dependencies:
            task = tasks[dependency]
            confirmation = task["state"]["confirmation"]
            evidence = confirmation["evidence"]
            require(confirmation["run_id"] == task["state"]["run_id"] and
                    confirmation["verifier"] == "gitlab-merge" and evidence["project"] == self.project and
                    evidence["target"] == self.target, "Each prerequisite needs a confirmation for this target")
            self.git("merge-base", "--is-ancestor", evidence["merge_sha"], tip)
        return tip


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True)
    parser.add_argument("--authority", required=True)
    parser.add_argument("--repository", required=True)
    parser.add_argument("--gitlab-project", required=True, type=int)
    parser.add_argument("--target", required=True)
    parser.add_argument("--epic", required=True)
    parser.add_argument("--journal", required=True, type=Path)
    sub = parser.add_subparsers(dest="action", required=True)
    merge = sub.add_parser("merge")
    merge.add_argument("task")
    merge.add_argument("mr", type=int)
    merge.add_argument("source")
    merge.add_argument("--required-job", required=True, action="append")
    merge.add_argument("--retry-pending", action="store_true",
                       help="retry the existing journaled merge after verifying the MR is still open")
    commit = sub.add_parser("dependent-commit")
    commit.add_argument("task")
    args = parser.parse_args()
    epic = GitLabEpic(args.binary, args.authority, args.repository, args.gitlab_project, args.target, args.epic, args.journal)
    if args.action == "merge":
        print(json.dumps(epic.merge(args.task, args.mr, args.source, args.required_job,
                                    retry_pending=args.retry_pending)))
    else:
        print(epic.dependent_commit(args.task))
