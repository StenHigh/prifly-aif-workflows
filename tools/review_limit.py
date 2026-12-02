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


def prior_findings(run, bodies, iteration, target, read):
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
    return texts, complete


def compare_findings(findings, known, complete, first):
    if first:
        return {"status": "unavailable", "reason": "first_round", "description": "Сравнение недоступно. Это первый раунд."}
    if not complete:
        return {"status": "unavailable", "reason": "incomplete_history",
                "description": "Сравнение недоступно. История предыдущих ревью неполна."}
    unique = list(dict.fromkeys(findings))
    return {"status": "available", "method": "exact_text_in_this_batch",
            "repeated": [text for text in unique if text in known],
            "new": [text for text in unique if text not in known]}


def followup_reports(run, batch, fixed_ref, gate_ref):
    """Follow authorized reviews in ledger order. Each fresh gate must consume the preceding one."""
    repeat_ids = {a["id"] for a in run["activations"].values()
                  if a["workflow_invocation_id"] == batch["id"] and a["stage_id"] == "owner-reviews"}
    bodies = sorted((inv for inv in run["invocations"].values() if inv.get("caller_stage_activation_id") in repeat_ids),
                    key=lambda inv: inv["owner_record_number"])
    for body in bodies:
        if body.get("outcome") not in ("partial", "succeeded"):
            continue
        child = one((inv for inv in run["invocations"].values()
                     if inv.get("parent_invocation_id") == body["id"]
                     and run["activations"][inv["caller_stage_activation_id"]]["stage_id"] == "review"), "authorized exact review")
        attempt = accepted_attempt(run, child, "review")
        inputs = attempt["context"]["inputs"]
        fresh = attempt["accepted"]["outputs"]["gate"]
        if (inputs["previous_gate"]["ref"] != gate_ref or inputs["implementation"]["ref"] != fixed_ref
                or child["output_refs"]["gate"] != fresh):
            raise ValueError("The exact review does not match this repair and previous gate")
        if body["outcome"] == "succeeded":
            raise ValueError("The exact review already cleared this repair")
        fix = accepted_attempt(run, body, "fix")
        correction = fix["accepted"]["outputs"]["implementation"]
        repair_inputs = fix["context"]["inputs"]
        if (fix["accepted"]["verdict"] != "pass" or repair_inputs["gate"]["ref"] != fresh
                or repair_inputs["implementation"]["ref"] != child["output_refs"]["implementation"]
                or body["output_refs"]["implementation"] != correction):
            raise ValueError("The next review target must come from the accepted repair of these findings")
        fixed_ref, gate_ref = correction, fresh
        yield attempt, fix


def question_data(run, read, *, for_owner=False):
    invocations = run["invocations"]
    activations = run["activations"]
    # Older Runs can still identify their review batch with the profiled namespace.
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
    if not 1 <= iteration <= limit:
        raise ValueError("The saved iteration exceeds the configured review limit")
    target = fixed["head_commit"]
    known, complete = prior_findings(run, bodies, iteration, target, read)
    extra = 0
    for attempt, fix in followup_reports(run, batch, fixed_ref, gate_ref):
        known.update(gate["findings"])
        review = attempt
        gate_ref = review["accepted"]["outputs"]["gate"]
        gate = read(gate_ref)
        reviewed = target
        fixed_ref = fix["accepted"]["outputs"]["implementation"]
        fixed = read(fixed_ref)
        target = fixed["head_commit"]
        if reviewed == target:
            raise ValueError("The follow-up repair returned the already reviewed commit")
        extra += 1
    pending = run.get("pending_decision") or {}
    decision_id = "review_repaired_commit"
    target_request = pending.get("owner_target") if pending.get("decision_id") == decision_id else None
    if target_request is None and not for_owner and run["status"] == "completed":
        stopped = [record for record in run["decision_ledger"]
                   if record.get("definition_id") == decision_id and record.get("status") == "answered"
                   and record.get("value") is False]
        if stopped:
            target_request = stopped[-1].get("owner_target")
    if (not target_request
            or target_request.get("target_ref") != fixed_ref or target_request.get("report_ref") != gate_ref
            or target_request.get("target_label") != target):
        raise ValueError("No open owner request for this repair and report")
    boundary = "Использованы все раунды" if iteration == limit else "Исчерпан автоматический бюджет"
    return {
        "schema_version": "classic-review-limit/1", "run_id": run["id"], "round": iteration, "limit": limit,
        "extra_reviews": extra,
        "question": f"{boundary} ({iteration}/{limit}). Проверить исправленный коммит {target} ещё раз?",
        "reviewed_commit": reviewed, "implementation": fixed,
        "last_fix": {"attempt_id": fix["id"], "summary": fix["accepted"]["summary"], "output": fixed_ref},
        "previous_review": {"attempt_id": review["id"], "gate": gate, "output": gate_ref},
        "comparison": compare_findings(gate["findings"], known, complete, iteration == 1 and extra == 0),
    }


def question_text(data):
    gate = data["previous_review"]["gate"]
    lines = [data["question"], f"Последнее исправление: {data['last_fix']['summary']}",
             f"Последнее ревью: {data['reviewed_commit']} ({gate['status']}).",
             f"Дополнительных ревью после лимита: {data['extra_reviews']}.", "Замечания последнего ревью:"]
    lines.extend(gate["findings"] or ["Замечаний нет."])
    comparison = data["comparison"]
    if comparison["status"] == "available":
        for label, field in (("Повторились", "repeated"), ("Новые", "new")):
            lines.append(f"{label}:")
            lines.extend(comparison[field] or ["Нет."])
    else:
        lines.append(comparison["description"])
    return "\n".join(lines)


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


def load_question(binary, project, run_id, *, for_owner=False):
    cli = [str(binary), "--json", "--project", str(project)]
    run = json.loads(subprocess.check_output([*cli, "run", "status", run_id]))["run"]
    return question_data(run, lambda ref: export_artifact(cli, ref), for_owner=for_owner)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--run", required=True)
    parser.add_argument("--text", action="store_true", help="Print the question for the owner")
    args = parser.parse_args()
    try:
        data = load_question(args.binary, args.project, args.run, for_owner=args.text)
    except (KeyError, ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Cannot prepare review-limit evidence: {exc}")
    print(question_text(data) if args.text else json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
