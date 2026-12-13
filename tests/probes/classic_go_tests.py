#!/usr/bin/env python3
"""Exercise the optional Classic launch with real Core and a local, scripted provider."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

from classic_epic import EpicStand
from readability_compare import submit
from shipping_task_limit import verify, write
import run_check as host


EXAMPLE = verify.ROOT / "examples/classic-go-tests"
LAUNCH = "classic-go-tests"


def install(stand, core):
    subprocess.run([sys.executable, "-B", EXAMPLE / "setup.py", "--repository", stand.repo,
                    "--binary", stand.binary, "--core", core], check=True, env=verify.cli_environment())


def configure(stand, core, *, busy):
    resources = "resources: {heavy: {limit: 1, stages: [verify]}}\n" if busy else ""
    (stand.folder / "extend.yaml").write_text("authoring: prifly-extension/5\nexclude: [improve]\n" + resources)
    install(stand, core)
    stand.call("project", "local", "set", "--repository", stand.repo,
               "--allow-executable", "python=" + str(Path(sys.executable).resolve()))
    provider = stand.root / "fake"
    shutil.copyfile(Path(__file__).with_name("fake_go_provider.py"), provider)
    provider.chmod(0o700)
    local = stand.repo / ".prifly/local.yaml"
    with local.open("a") as stream:
        stream.write(f"test_offload_profile: {stand.root}/profile.json\n"
                     f"environment: {{PILOT_SOURCE_SNAPSHOT: {stand.root}}}\n")
    stand.call("capacity", "set", "--capacity", "4", "--reason", "Test concurrent heavy admission")
    stand.commit()


def start(stand):
    task, _ = stand.taskfile(32)
    options = list(stand.options(task)) + ["--allow-execution"]
    options[options.index("aif-classic")] = LAUNCH
    preview = stand.call("project", "questionnaire", *options, "--prepare")
    receipt = stand.call("project", "start", *options, "--expected-launch-digest", preview["review_digest"])
    rid = receipt["run_id"]
    stand.runs.append(rid)
    assert receipt["schema_version"] == "project-start/12"
    assert receipt["run"]["schema_version"] == "core-read/47"
    for _ in range(5):
        stand.call("run", "drive", rid)
        task = stand.task(rid)
        if task["skill_refs"][0]["id"].endswith("/aif-implement-bridge"):
            _, verdict, values = host.answer(task, "pass")
            submit(stand.binary, stand.authority, rid, task, verdict, values)
            return rid, values["implementation"]["head_commit"]
        stand.reply(rid, task, 0, True)
    raise AssertionError("Did not reach implement")


def calls(stand):
    return [line.split()[0] for line in (stand.root / "calls").read_text().splitlines()]


def fixture(stand, mode):
    rid, revision = start(stand)
    root = stand.root
    (root / "mode").write_text(mode)
    # An intentionally unsupported Go version makes local setup fail offline.
    archive = subprocess.check_output(["git", "-C", stand.repo, "archive", "--prefix=prifly/",
                                       revision, "go.mod", "hello.txt"])
    (root / "source.tar").write_bytes(archive)
    pin = dict(revision=revision, suite="go-test", sha256=hashlib.sha256(archive).hexdigest())
    if mode == "mismatch":
        pin["revision"] = "a" * 40
    write(root / "source.json", pin)
    provider = dict(name="fake", profile="cpu", cli=str(root / "fake"), version="1",
                    auth_ref="fixture", timeout_seconds=120, budget_milliunits=40)
    memory = 0 if mode == "tests_failed" else 2**50
    write(root / "profile.json", dict(snapshot=pin, min_available_memory_mib=memory, providers=[provider]))
    print(mode, rid, flush=True)
    return rid


def export(stand, ref):
    write(stand.root / "ref.json", ref)
    path = stand.root / "export.json"
    path.unlink(missing_ok=True)
    stand.call("artifact", "export", "--ref", stand.root / "ref.json", "--output", path)
    data = path.read_bytes()
    assert ref["digest"] == "sha256:" + hashlib.sha256(data).hexdigest()
    return json.loads(data)


def attempts(run):
    return [a for a in run["attempts"].values() if a.get("test_placement")]


def check_report(stand, rid, expected, verdict, reason):
    run = stand.state(rid)["run"]
    attempt, = [a for a in attempts(run) if a.get("accepted", {}).get("verdict") == verdict]
    ref = attempt["accepted"]["outputs"]["report"]
    report = export(stand, ref)
    print(expected, verdict, attempt["test_placement"]["reason"], ref, calls(stand), flush=True)
    assert report["outcome"] == expected and attempt["test_placement"]["reason"] == reason
    if verdict == "pass":
        assert stand.task(rid)["skill_refs"][0]["id"].endswith("/aif-verify-bridge")
    else:
        assert run["outcome"] == "rejected"
        assert all(a["stage_id"] != "verify" for a in run["activations"].values())


def recovery(stand):
    rid = fixture(stand, "lost")
    stand.call("run", "drive", rid)
    stand.call("run", "drive", rid)
    check_report(stand, rid, "passed", "pass", "memory_low")
    assert calls(stand) == ["probe", "execute", "recover"]
    # The first Run is waiting for a verify answer and still holds heavy.
    failed = fixture(stand, "tests_failed")
    stand.call("run", "drive", failed)
    check_report(stand, failed, "tests_failed", "fail", "heavy_busy")
    before = calls(stand)
    assert before == ["probe", "execute", "recover", "probe", "execute"]

    submit(stand.binary, stand.authority, rid, stand.task(rid), "fail", {})
    stand.call("run", "drive", rid)
    options = ("project", "continue", "--repository", stand.repo, "--launch", LAUNCH,
               "--source-run", rid, "--host", "codex-cli", "--allow-execution")
    prepared = stand.call(*options, "--prepare")
    plan = prepared["recovery"]
    assert plan["frontier_stage_id"] == "verify" and "tests" in {a["stage_id"] for a in plan["reused"]}
    continued = stand.call(*options, "--expected-launch-digest", prepared["review_digest"])["run_id"]
    stand.runs.append(continued)
    stand.call("run", "drive", continued)
    assert stand.task(continued)["skill_refs"][0]["id"].endswith("/aif-verify-bridge")
    assert not attempts(stand.state(continued)["run"])
    assert calls(stand) == before
    print("continued", continued, plan["frontier_stage_id"], calls(stand))


def unavailable(stand):
    rid = fixture(stand, "overage")
    stand.refused("run", "drive", rid, code="test_execution_unavailable")
    assert calls(stand) == ["probe"]
    (stand.root / "mode").write_text("decline")
    stand.refused("run", "drive", rid, code="test_execution_unavailable")
    waiting = stand.state(rid)["run"]
    assert waiting["status"] == "ready" and not waiting["active_attempt_ids"]
    declined, = attempts(waiting)
    assert export(stand, declined["accepted"]["outputs"]["report"])["outcome"] == "provider_declined"
    profile = stand.root / "profile.json"
    write(profile, {**json.loads(profile.read_bytes()), "min_available_memory_mib": 0})
    stand.call("run", "drive", rid)
    settled = attempts(stand.state(rid)["run"])
    assert len(settled) == 2 and len({a["stage_activation_id"] for a in settled}) == 1
    local, = [a for a in settled if a["test_placement"]["site"] == "local"]
    assert local["test_placement"]["reason"] == "local_available"
    assert local["accepted"]["verdict"] == "needs_revision"
    assert export(stand, local["accepted"]["outputs"]["report"])["outcome"] == "local_failed"
    assert calls(stand) == ["probe", "probe", "execute"]
    print("declined then local_failed", rid, calls(stand))


def uncertain(stand):
    rid = fixture(stand, "uncertain")
    stand.refused("run", "drive", rid)
    stand.refused("run", "drive", rid, code="recovery_required")
    run = stand.state(rid)["run"]
    assert run["status"] == "uncertain" and run["has_unresolved_effects"]
    attempt, = run["active_attempt_ids"]
    job = (stand.root / "calls").read_text().splitlines()[-1].split()[1]
    proof = stand.root / job
    options = ("run", "resolve", rid, "--attempt", attempt, "--outcome", "applied",
               "--reason", "Fixture confirms stopped session", "--test-report")
    write(stand.root / "wrong.json", {**json.loads(proof.read_bytes()), "phase": "stopping"})
    stand.refused(*options, stand.root / "wrong.json", code="invalid_resolution")
    assert stand.state(rid)["run"]["status"] == "uncertain"
    stand.call(*options, proof)
    stand.call("run", "drive", rid)
    run = stand.state(rid)["run"]
    assert run["status"] == "failed" and not run["has_unresolved_effects"]
    recovered, = attempts(run)
    assert not recovered.get("accepted")
    assert export(stand, recovered["recovered_test_report"]) == json.loads(proof.read_bytes())
    assert calls(stand) == ["probe", "execute", "recover"]
    print("reconciled", rid, recovered["recovered_test_report"], calls(stand))


def negative(stand):
    rid = fixture(stand, "cloud_failed")
    stand.call("run", "drive", rid)
    check_report(stand, rid, "cloud_failed", "needs_revision", "memory_low")
    rid = fixture(stand, "mismatch")
    stand.refused("run", "drive", rid, code="test_execution_unavailable")
    assert calls(stand) == ["probe", "execute", "probe"]
    rejected, = attempts(stand.state(rid)["run"])
    assert export(stand, rejected["accepted"]["outputs"]["report"])["outcome"] == "input_rejected"
    print("revision mismatch", rid, calls(stand))


def legacy(stand, core):
    before = stand.snapshot()
    install(stand, core)
    assert stand.snapshot() == before
    stand.commit()
    for profile in ("fast", "full", "ultra"):
        _, docs = verify.compile_package(stand.binary, stand.authority, stand.repo, "aif-classic",
                                         stand.root / profile, profile=profile)
        stages = docs["aif:workflow/classic"]["definition"]["stages"]
        assert "tests" not in stages and stages["implement"]["on"]["pass"] == "verify"
        print("legacy", profile)


def main():
    cases = {case.__name__: case for case in (recovery, uncertain, unavailable, negative, legacy)}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--stable", type=Path, required=True)
    parser.add_argument("--case", choices=cases, action="append")
    args = parser.parse_args()
    for name in args.case or cases:
        stand = EpicStand(args.stable if name == "legacy" else args.binary)
        try:
            if name == "legacy":
                legacy(stand, args.core)
            else:
                (stand.repo / "go.mod").write_text("module example.invalid/fixture\n")
                configure(stand, args.core, busy=name == "recovery")
                cases[name](stand)
        finally:
            stand.close()
        print(name, "PASS", flush=True)


if __name__ == "__main__":
    main()
