#!/usr/bin/env python3
"""Offline CPU provider. All state belongs to one temporary test project."""

import json
from pathlib import Path
import sys


command = sys.argv[1]
args = dict(zip(sys.argv[2::2], sys.argv[3::2], strict=True))
assert args["--profile"] == "cpu"
root = Path(__file__).parent
mode = (root / "mode").read_text()
with (root / "calls").open("a") as stream:
    print(command, args.get("--job-id", "-"), file=stream)

if command == "probe":
    print(json.dumps(dict(version="1", profile="cpu", authorized=True, availability="ready",
                          balance_milliunits=1000, rate_milliunits_per_hour=80,
                          no_paid_overage=mode != "overage")))
elif command == "recover":
    if mode == "uncertain":
        raise SystemExit(1)
    print((root / args["--job-id"]).read_text())
else:
    assert command == "execute" and mode != "overage"
    job = args["--job-id"]
    pin = json.loads((Path(args["--snapshot"]) / "source.json").read_bytes())
    record = dict(job=job, phase="stopped", reservation=0, outcome="provider_declined")
    if mode != "decline":
        failed = mode in ("tests_failed", "uncertain")
        record.update(attempt=args["--attempt-id"], endpoint="fake-cpu", snapshot=pin,
                      outcome="tests_failed" if failed else "passed")
        if mode == "cloud_failed":
            record.update(outcome=mode, execution_error="fixture setup failed")
        else:
            record["report"] = dict(job=job, snapshot=pin, outcome="tests", exit_code=int(failed),
                                    test_uid=1000, test_gid=1000, temporary_directory_mode="0750",
                                    setup_seconds=1, test_seconds=0.01, cpu_count=2, stderr="",
                                    stdout="FAIL" if failed else "ok  example.invalid/fixture  0.01s")
        with (root / job).open("x") as stream:
            json.dump(record, stream)
        if mode in ("lost", "uncertain"):
            raise SystemExit(1)
    print(json.dumps(record))
