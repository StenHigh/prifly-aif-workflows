"""Publish exact task bytes and bind the UI/UX configuration to the Fix base."""

import hashlib
import json
import os
from pathlib import Path
import sys


def digest(raw):
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def publish(slot, raw):
    Path(slot["path"]).write_bytes(raw)
    return {
        "artifact_id": slot["artifact_id"],
        "revision": slot["revision"],
        "digest": digest(raw),
    }


def main():
    envelope = json.load(sys.stdin)
    context = json.loads(Path(os.environ["PRIFLY_CONTEXT_FILE"]).read_bytes())
    source = context["inputs"]["task"]
    raw_task = Path(source["path"]).read_bytes()
    if digest(raw_task) != source["ref"]["digest"]:
        raise ValueError("Task bytes differ from the source artifact digest")

    implementation = json.loads(Path(context["inputs"]["implementation"]["path"]).read_bytes())
    configuration = json.loads(Path("configuration.json").read_bytes())
    for lens in ("ui", "ux"):
        configuration[lens]["base_commit"] = implementation["base_commit"]
    slots = context["outputs"]
    result = {
        "schema_version": "1",
        "run_id": envelope["run_id"],
        "step_instance_id": envelope["step_instance_id"],
        "attempt_id": envelope["attempt_id"],
        "envelope_digest": os.environ["PRIFLY_ENVELOPE_DIGEST"],
        "verdict": "pass",
        "outputs": {
            "review_task": publish(slots["review_task"], raw_task),
            "configuration": publish(slots["configuration"], json.dumps(configuration).encode()),
        },
        "evidence_refs": [],
        "effect_receipt_refs": [],
        "summary": "Published the full task and the UI/UX configuration for this candidate",
    }
    with os.fdopen(3, "w") as stream:
        json.dump(result, stream)
        stream.write("\n")


if __name__ == "__main__":
    main()
