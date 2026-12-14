"""Only dispatch a snapshot of the commit recorded by Classic implement."""

import json
import os
from pathlib import Path
import sys

import prifly_colab_worker as worker


def main():
    env = os.environ
    context = worker.strict_json(Path(env["PRIFLY_CONTEXT_FILE"]).read_bytes(), lower_keys=False)
    implementation = worker.strict_json(Path(context["inputs"]["implementation"]["path"]).read_bytes())
    manifest = worker.strict_json(env["PRIFLY_TEST_SNAPSHOT"])
    try:
        approved = worker.approved_snapshot(Path(env["PILOT_SOURCE_SNAPSHOT"]))
    except (KeyError, OSError, ValueError):
        error = "Missing or unapproved Go snapshot"
    else:
        error = "Approved revision differs from implementation.head_commit"
        if approved["revision"] == implementation["head_commit"]:
            return worker.main()

    # No provider call was made. Use Core's zero-reservation refusal protocol.
    envelope = worker.strict_json(sys.stdin.buffer.read(), lower_keys=False)
    report = {"site": env["PRIFLY_TEST_SITE"], "job": envelope["attempt_id"],
              "outcome": "input_rejected", "phase": "stopped", "reservation": 0,
              "execution_error": error}
    if report["site"] == "cloud":
        report["provider"] = env["PRIFLY_TEST_PROVIDER"]
        report["job"] = worker.identity(envelope["run_id"], envelope["stage_activation_id"], manifest)
    result = worker.result_for(envelope, report, context["outputs"]["report"])
    os.write(3, (json.dumps(result) + "\n").encode())


if __name__ == "__main__":
    main()
