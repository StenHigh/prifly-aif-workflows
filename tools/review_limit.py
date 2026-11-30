#!/usr/bin/env python3
"""Read the evidence for Classic's last accepted review repair from a Pri-Fly Run."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def one(items, description):
    values = list(items)
    if len(values) != 1:
        raise ValueError(f"Expected exactly one {description}, found {len(values)}")
    return values[0]


def accepted_attempt(run, body, stage):
    activation = one((a for a in run["activations"].values()
                      if a["workflow_invocation_id"] == body["id"] and a["stage_id"] == stage
                      and a["kind"] == "step" and a["status"] == "completed"), f"completed {stage} stage")
    step = run["steps"][activation["step_instance_id"]]
    return one((run["attempts"][i] for i in step["attempt_ids"]
                if run["attempts"][i].get("accepted") and run["attempts"][i]["status"] == "completed"
                and run["attempts"][i]["accepted"]["outputs"] == step["outputs"]), f"accepted {stage} attempt")


def compare_findings(run, bodies, iteration, findings, target, read):
    if iteration == 1:
        return {"status": "unavailable", "reason": "first_round", "description": "Сравнение недоступно. Это первый раунд."}
    complete = sorted(bodies) == list(range(1, iteration + 1))
    texts = set()
    for index in range(1, iteration):
        try:
            review = accepted_attempt(run, bodies[index], "review")
            previous_commit = read(review["context"]["inputs"]["implementation"]["ref"])["head_commit"]
        except (OSError, KeyError, ValueError, subprocess.CalledProcessError):
            complete = False
            continue
        if target == previous_commit:
            raise ValueError("An earlier round already reviewed this repair commit")
        try:
            texts.update(read(review["accepted"]["outputs"]["gate"])["findings"])
        except (OSError, KeyError, ValueError, subprocess.CalledProcessError):
            complete = False
    if not complete:
        return {"status": "unavailable", "reason": "incomplete_history",
                "description": "Сравнение недоступно. История предыдущих ревью неполна."}
    unique = list(dict.fromkeys(findings))
    return {"status": "available", "method": "exact_text_in_this_batch",
            "repeated": [text for text in unique if text in texts],
            "new": [text for text in unique if text not in texts]}


def question_data(run, read):
    invocations = run["invocations"]
    activations = run["activations"]
    batch = one((inv for inv in invocations.values()
                 if inv.get("parent_invocation_id") == run["root_workflow_invocation_id"]
                 and inv["workflow_ref"]["id"] in ("aif:workflow/review-batch", "aif-profiled:workflow/review-batch")
                 and activations[inv["caller_stage_activation_id"]]["stage_id"] == "review"), "root Classic review batch")
    repeat = one((a for a in activations.values() if a["workflow_invocation_id"] == batch["id"]
                  and a["stage_id"] == "round" and a.get("repeat", {}).get("last_decision", {}).get("route") == "on_limit"),
                 "ordinary review limit")
    decision = repeat["repeat"]["last_decision"]
    body = invocations[decision["body_workflow_invocation_id"]]
    iteration = body["iteration"]
    if body["outcome"] != "partial" or iteration != decision["iteration"] or body["caller_stage_activation_id"] != repeat["id"]:
        raise ValueError("The limit is not linked to an accepted review repair")
    review = accepted_attempt(run, body, "review")
    fix = accepted_attempt(run, body, "fix")
    gate_ref = review["accepted"]["outputs"]["gate"]
    fixed_ref = fix["accepted"]["outputs"]["implementation"]
    if (fix["accepted"]["verdict"] != "pass" or fix["context"]["inputs"]["gate"]["ref"] != gate_ref
            or body["output_refs"].get("implementation") != fixed_ref):
        raise ValueError("The accepted fix and last review do not match")
    reviewed = read(review["context"]["inputs"]["implementation"]["ref"])["head_commit"]
    fixed = read(fixed_ref)
    if fixed["head_commit"] == reviewed:
        raise ValueError("The last fix returned the already reviewed commit")
    gate = read(gate_ref)
    if gate["gate"] != "review" or not gate["blocking"]:
        raise ValueError("The recorded fix does not follow a blocking review gate")
    bodies = {inv["iteration"]: inv for inv in invocations.values() if inv.get("caller_stage_activation_id") == repeat["id"]}
    limit = read(batch["input_refs"]["review_round_limit"])
    if iteration != limit:
        raise ValueError("The saved iteration does not match the configured review limit")
    target = fixed["head_commit"]
    return {
        "schema_version": "classic-review-limit/1", "run_id": run["id"], "round": iteration, "limit": limit,
        "question": f"Лимит ревью исчерпан ({iteration}/{limit}). Последнее исправление принято. Проверить коммит {target} ещё раз?",
        "reviewed_commit": reviewed, "implementation": fixed,
        "last_fix": {"attempt_id": fix["id"], "summary": fix["accepted"]["summary"], "output": fixed_ref},
        "previous_review": {"attempt_id": review["id"], "gate": gate, "output": gate_ref},
        "comparison": compare_findings(run, bodies, iteration, gate["findings"], target, read),
    }


def export_artifact(cli, ref):
    with tempfile.TemporaryDirectory(prefix="classic-review-limit-") as export:
        source, target = Path(export) / "ref.json", Path(export) / "artifact"
        source.write_text(json.dumps(ref))
        subprocess.run([*cli, "artifact", "export", "--ref", source, "--output", target],
                       stdout=subprocess.DEVNULL, check=True)
        raw = target.read_bytes()
        if "sha256:" + hashlib.sha256(raw).hexdigest() != ref["digest"]:
            raise ValueError("Exported artifact digest differs from the Run record")
        return json.loads(raw)


def load_question(binary, project, run_id):
    cli = [str(binary), "--json", "--project", str(project)]
    run = json.loads(subprocess.check_output([*cli, "run", "status", run_id]))["run"]
    return question_data(run, lambda ref: export_artifact(cli, ref))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--run", required=True)
    args = parser.parse_args()
    try:
        data = load_question(args.binary, args.project, args.run)
    except (KeyError, ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Cannot prepare review-limit evidence: {exc}")
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
