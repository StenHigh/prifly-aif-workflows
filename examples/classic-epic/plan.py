#!/usr/bin/env python3
"""Build the example's approved graph with the exact compiled result schema."""

import argparse
import json
from pathlib import Path


def plan(coordinator, output, operator):
    for file in output.rglob("*.json"):
        document = json.loads(file.read_bytes())
        if document.get("id") == "aif-epic-example:workflow/classic":
            schema = document["outputs"]["implementation"]["schema_ref"]
            break
    else:
        raise ValueError("Compile the epic-classic package first")
    tasks = []
    for identity, dependencies, description in (
        ("B", [], "Add B.txt with exactly one line Accepted B and run sh check.sh."),
        ("C", [], "Add C.txt with exactly one line Accepted C and run sh check.sh."),
        ("D", ["B", "C"], "Verify both accepted files in the pinned epic checkout and run sh check.sh."),
    ):
        tasks.append({"id": identity, "description": description, "depends_on": dependencies,
                      "launches": ["epic-classic"], "inputs": {"task": {"value": {
                          "title": f"Epic task {identity}", "description": description}}},
                      "result": {"output": "implementation", "schema": schema, "verifier": "gitlab-merge"}})
    return {"schema_version": "epic-plan/1", "orchestrator_run_id": coordinator, "completion_stage": "wait",
            "approved_by": operator, "host": "codex-app", "answerers": [operator], "parallelism": 2, "tasks": tasks}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("coordinator")
    parser.add_argument("compiled", type=Path)
    parser.add_argument("operator")
    args = parser.parse_args()
    print(json.dumps(plan(args.coordinator, args.compiled, args.operator), indent=2))
