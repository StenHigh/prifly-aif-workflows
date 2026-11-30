#!/usr/bin/env python3
"""Compile the AI Factory packages with a real Pri-Fly binary and check the sealed contracts.

No network, AI Factory runtime or LLM is involved: host skills are stubs. Pinned inert schema dependencies are explicitly imported into
disposable authorities; no Run starts.
"""

import argparse
import hashlib
import json
import platform
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
PACKAGES = ("aif-classic", "aif-fanout", "aif-feature", "aif-fix", "aif-profiled", "aif-review-evidence", "aif-ui-ux", "openclaw-test-audit")
HOSTS = {"codex-cli": ".codex/skills", "codex-app": ".agents/skills", "claude-code": ".claude/skills"}
CLASSIC_SKILLS = ("aif-warmup", "aif-plan", "aif-improve", "aif-implement", "aif-verify", "aif-security-checklist", "aif-review", "aif-commit", "aif-fix",)
IMPROVE_REFERENCES = ("LIST-MODE.md", "CHECK-MODE.md", "EXAMPLES.md", "VALIDATOR.md")
PROFILE_CAPTURES = {
    "fast": {"kind": "exact_file", "path": ".ai-factory/PLAN.md"},
    "full": {"kind": "direct_child_file", "path": ".ai-factory/plans"},
    "ultra": {"kind": "direct_child_tree", "path": ".ai-factory/plans", "entrypoint": "index.md"},
}
PLAN_STEPS = ("aif:step/plan", "aif:step/improve", "aif:step/implement")
# The gates read the plan without writing it: a materialise-only binding, which
# is what puts a read-only step on StepDefinition v8 (0.13.31).
READ_STEPS = ("aif:step/verify", "aif:step/review", "aif:step/review-challenge")

# WorkflowRevision v6 closes the verdict set, `blocked` included; a stage answers
# for all of it, by a route or by declaring the verdict impossible.
STEP_VERDICTS = ("pass", "fail", "needs_revision", "no_work", "blocked")
# The graphs that run a gate are on v6, the first revision that can route
# `blocked`; the root is on v8, which adds `resumable`; the rest stay on v4,
# whose four verdicts are all they can see.
GATE_GRAPHS = ("aif:workflow/classic", "aif:workflow/verify-once", "aif:workflow/review-once")
GATE_STEPS = ("aif:step/verify", "aif:step/review", "aif:step/security")
ROUND_CEILING = 8
CLASSIC_DECISIONS = {
    "plan_profile": "preflight",
    "plan_tests": "preflight",
    "plan_logging": "preflight",
    "plan_docs": "preflight",
    "roadmap_linkage": "preflight",
    "roadmap_milestone": "preflight",
    "plan_constraints": "preflight",
    "improve_apply": "runtime",
    "gate_checks": "preflight",
    "gate_warnings": "preflight",
}
# `fast` keeps the whole plan in one file, so how logging and documentation are
# split across plan files is not a question anybody has to answer under it.
FAST_APPLICABILITY = {"plan_logging": "inactive", "plan_docs": "inactive", "roadmap_milestone": "conditional"}


def by_id(entries, key="id"):
    return {entry[key]: entry for entry in entries}


def run(binary, *arguments, expect_ok=True):
    result = subprocess.run([str(binary), "--json", *map(str, arguments)], capture_output=True, text=True, timeout=120)
    if expect_ok:
        assert result.returncode == 0, f"{arguments}: {result.stderr}"
        document = json.loads(result.stdout)
        # A refused control command can still exit zero: the refusal is recorded
        # in its receipt. Reading only the status made this fixture count one
        # such refusal as a success for as long as it existed.
        rejection = (document.get("receipt") or {}).get("rejection")
        assert not rejection, f"{arguments}: refused in its receipt: {rejection}"
        return document
    assert result.returncode != 0, f"{arguments} unexpectedly succeeded: {result.stdout}"
    # The whole stream, deliberately: a refusal ends stderr with the Problem
    # envelope, but a command that already wrote a pre-dispatch summary leaves it
    # in front. Callers here match on the stable code; anything parsing this must
    # take the last document, not the stream.
    return result.stderr


def git(*arguments):
    subprocess.run(
        ["git", "-c", "user.name=prifly-aif-workflows", "-c", "user.email=ci@example.invalid", "-c", "commit.gpgsign=false", *map(str, arguments)],
        check=True,
        capture_output=True,
        timeout=60,
    )


def prepare_repository(binary, root, *, source_root=None):
    source_root = ROOT if source_root is None else source_root
    repository = root / "repository"
    authority = root / "authority"
    repository.mkdir()
    git("-C", repository, "init", "-q", "-b", "main")
    # `prifly-project-profile/3` initialises host-neutral: a host the package
    # compiles for has to be attached on purpose.
    hosts = [argument for host in HOSTS for argument in ("--host", host)]
    run(binary, "project", "init", "--repository", repository, "--state-root", authority, *hosts)
    # This mutating setup is explicit; compile and prepare never install dependencies.
    if (source_root / "contracts/lock.json").is_file():
        # The release comparison runs each tag's own setup in isolation.
        install = subprocess.run(
            [sys.executable, "-B", str(source_root / "tools/install_composition_contracts.py"),
             "--binary", str(binary), "--project", str(authority)],
            capture_output=True, text=True, timeout=120,
        )
        assert install.returncode == 0, install.stderr
    for name in PACKAGES:
        shutil.copytree(source_root / name, repository / ".prifly" / "workflows" / name)
    for skills_root in HOSTS.values():
        for skill, names in (("aif-plan", ("TASK-FORMAT.md",)), ("aif-implement", ("IMPLEMENTATION-GUIDE.md", "LOGGING-GUIDE.md"))):
            for name in names:
                path = repository / skills_root / skill / "references" / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("# Fixture reference " + name + "\n")
        for skill in CLASSIC_SKILLS:
            path = repository / skills_root / skill / "SKILL.md"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"# {skill}\n")
        severity = repository / skills_root / "aif-review" / "references" / "SEVERITY.md"
        severity.parent.mkdir(parents=True, exist_ok=True)
        severity.write_text("# Fixture review severity\n")
        # A skill's own reference files are not carried by pinning the skill,
        # so the package pins each one and the host root must hold them.
        for reference in IMPROVE_REFERENCES:
            path = repository / skills_root / "aif-improve" / "references" / reference
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(f"# {reference}\n")
    profile = (repository / ".prifly" / "project.yaml").read_text()
    profile = profile.replace("packages: {}\n", "packages:\n" + "".join(f"  {name}:\n    source: .prifly/workflows/{name}\n" for name in PACKAGES))
    profile = profile.replace(
        "launches: {}\n",
        "launches:\n"
        "  aif-feature:\n    title: Small feature\n    description: Bounded native fast feature.\n    kind: workflow\n    workflow: .prifly/workflows/aif-feature/workflow.yaml\n"
        "  aif-classic:\n    title: AI Factory classic development workflow\n    description: Canonical AI Factory development workflow with bounded plan improvement.\n    kind: workflow\n    workflow: .prifly/workflows/aif-classic/workflow.yaml\n"
        "  aif-fanout:\n    title: AI Factory fan-out plan refinement\n    description: Optional AI Factory plan refinement with independent review perspectives.\n    kind: workflow\n    workflow: .prifly/workflows/aif-fanout/workflow.yaml\n"
        "  aif-fix:\n    title: AI Factory bug fix workflow\n    description: Fix a specific bug with regression evidence; complex bugs use their own fix-plan executed by aif-fix.\n    kind: workflow\n    workflow: .prifly/workflows/aif-fix/workflow.yaml\n"
        "  aif-ui-ux:\n    title: UI and UX review\n    description: Owned environment and sequential product readers.\n    kind: workflow\n    workflow: .prifly/workflows/aif-ui-ux/workflow.yaml\n"
        "  openclaw-test-audit:\n    title: Test audit\n    description: Independent audit of changed tests.\n    kind: workflow\n    workflow: .prifly/workflows/openclaw-test-audit/workflow.yaml\n"
        "  aif-review-evidence:\n    title: AI Factory review evidence\n    description: Check declared review coverage against the current candidate.\n    kind: workflow\n    workflow: .prifly/workflows/aif-review-evidence/workflow.yaml\n"
        "  aif-profiled:\n    title: AI Factory profiled development workflow\n    description: The classic route with every step declaring the model profile it wants.\n    kind: workflow\n    workflow: .prifly/workflows/aif-profiled/workflow.yaml\n",
    )
    (repository / ".prifly" / "project.yaml").write_text(profile)
    return repository, authority


REGISTRY = Path.home() / ".prifly" / "monitor" / "sources"


def forget_authority(authority):
    """Drop the monitor's registry entry for an authority this run created.

    `project init` and every `run start` register the authority for the
    user's monitor, and a
    fixture that builds its authority in a temporary directory leaves that
    entry pointing at nothing once the directory is gone. The owner's rule is
    that a test Run is cleaned up by whoever started it, and the registry is
    part of what a Run leaves behind.
    """
    if not REGISTRY.is_dir():
        return 0
    # The engine records the real path; a temporary directory on macOS is
    # handed out as /var/... and lives at /private/var/... — comparing the
    # unresolved string removed nothing and reported zero, which read as clean.
    wanted = Path(authority).resolve()
    removed = 0
    for entry in REGISTRY.iterdir():
        if entry.is_file() and Path(entry.read_text().strip()).resolve() == wanted:
            entry.unlink()
            removed += 1
    return removed


def compile_package(binary, authority, repository, package, output, host="codex-cli", profile=None):
    arguments = ["--project", authority, "project", "compile", "--repository", repository, "--package", package, "--host", host, "--output", output]
    if profile:
        arguments += ["--package-profile", profile]
    result = run(binary, *arguments)
    documents = {}
    for component in result["components"]:
        if component["kind"] in ("workflow", "step"):
            documents[component["ref"]["id"]] = json.loads((output / component["path"]).read_text())
    return result, documents


def applicability_under(binary, authority, repository, package_profile=None):
    arguments = ["--project", authority, "project", "questionnaire", "--repository", repository, "--package", "aif-classic"]
    if package_profile:
        arguments += ["--package-profile", package_profile]
    questionnaire = run(binary, *arguments)
    states = by_id(questionnaire["decision_states"])
    assert {name: state["phase"] for name, state in states.items()} == CLASSIC_DECISIONS, questionnaire["decision_states"]
    applicability = {name: state["applicability"] for name, state in states.items()}
    # A decision the profile switched off is left out of the phase lists, so the
    # two lists together must still account for every declared decision.
    for phase in ("preflight", "runtime"):
        expected = {name for name, state in applicability.items() if state != "inactive" and CLASSIC_DECISIONS[name] == phase}
        assert set(by_id(questionnaire[phase])) == expected, (phase, questionnaire[phase])
    return questionnaire, applicability


def expected_applicability(**overrides):
    return {name: overrides.get(name, FAST_APPLICABILITY.get(name, "applicable")) for name in CLASSIC_DECISIONS}


def check_questionnaire(binary, authority, repository):
    questionnaire, applicability = applicability_under(binary, authority, repository)
    assert questionnaire["schema_version"] == "project-questionnaire/4", questionnaire["schema_version"]
    assert questionnaire["project_profile_version"] == "prifly-project-profile/3", questionnaire["project_profile_version"]
    # The form reports what it read from the sealed catalog; a question a skill
    # invents mid-Run is not covered by it and must not look answered here.
    assert questionnaire["known_questions_only"] is True, questionnaire
    assert [(entry["id"], entry["default"]) for entry in questionnaire["profiles"]] == [("fast", True), ("full", False), ("ultra", False)], questionnaire["profiles"]
    assert applicability == expected_applicability(), applicability
    milestone = by_id(questionnaire["preflight"])["roadmap_milestone"]
    assert milestone["when"]["answers"] == {"roadmap_linkage": "link"}, milestone
    # The two questions `fast` switches off are not gone, they belong to the
    # deeper plan layouts; asking under `full` is what tells the two apart.
    _, deeper = applicability_under(binary, authority, repository, "full")
    assert deeper == expected_applicability(plan_logging="applicable", plan_docs="applicable"), deeper


def check_classic(binary, authority, repository, root):
    listed = run(binary, "--project", authority, "project", "workflows", "--repository", repository)
    assert [launch["id"] for launch in listed["launches"]] == list(PACKAGES), listed
    check_questionnaire(binary, authority, repository)

    extend_path = repository / ".prifly" / "workflows" / "aif-classic" / "extend.yaml"
    reviewed_extend = extend_path.read_text()
    extend_path.write_text("profile: fast\nsettings:\n  improve-batch: {improve_round_limit: 2}\n  improve-series: {improve_batch_limit: 2}\nexclude: [improve, verify, security, review]\nextensions: []\n")

    output = root / "classic"
    result, documents = compile_package(binary, authority, repository, "aif-classic", output)
    # 49 until 1.41.0; the second reviewer added a step, its findings schema and its bridge.
    # The parameterised task is now an owned reachable schema, beside the
    # exact shared contracts that remain external.
    assert result["package"]["id"] == "aif:package/classic" and len(result["components"]) == 49, (result["package"], len(result["components"]))
    for name in ("implement", "fix", "commit"):
        outputs = documents[f"aif:step/{name}"]["outputs"]
        diff = outputs["diff"]
        schema = diff["schema_ref"]
        assert (schema["id"], schema["version"]) == ("core:schema/git-diff", "1.0.0"), (name, schema)
        assert diff["required_for"] == ["pass"], (name, diff)
        if name == "implement":
            assert "step_diff" not in outputs, name
        else:
            step_diff = outputs["step_diff"]
            assert step_diff["schema_ref"] == schema and not step_diff.get("required_for"), (name, step_diff)
    catalog = by_id(json.loads((output / "decisions.json").read_text())["decisions"])
    assert {name: entry["phase"] for name, entry in catalog.items()} == CLASSIC_DECISIONS, sorted(catalog)
    assert catalog["plan_profile"]["destination"]["kind"] == "package_profile", catalog["plan_profile"]
    assert catalog["roadmap_milestone"]["when"]["answers"] == {"roadmap_linkage": "link"}, catalog["roadmap_milestone"]
    # Run 6 converged 28 → 24 → 9 findings and then ran out of rounds at three,
    # a ceiling the project could not lift. Eight has to stay reachable, and the
    # loops have to allow what the schema permits.
    limit = json.loads((ROOT / "aif-classic" / "schemas" / "round-limit.yaml").read_text().split("maximum:")[1])
    assert limit == ROUND_CEILING, limit
    for workflow_id in ("aif:workflow/verify-batch", "aif:workflow/review-batch", "aif:workflow/improve-batch"):
        stages = documents[workflow_id]["definition"]["stages"]
        if workflow_id == "aif:workflow/review-batch":
            assert stages["round"]["max_iterations"] == ROUND_CEILING
            assert stages["choose"]["branches"][-1]["next"] == "round"
            assert stages["more-series"]["max_iterations"] == 1
            assert documents["aif:workflow/review-series"]["definition"]["stages"]["round"]["max_iterations"] == 1
            continue
        repeat = next(stage for stage in stages.values() if stage["kind"] == "repeat")
        assert repeat["max_iterations"] == ROUND_CEILING, (workflow_id, repeat["max_iterations"])

    # A verdict with no declared handler ends the whole Run. The gates are the
    # steps most likely to report one that is not `pass`, so every stage that
    # runs a gate routes `needs_revision` somewhere instead of dying on it.
    # Falling back to an earlier revision would silently drop the completeness
    # the compiler now enforces, so the revision itself is pinned.
    for name, document in documents.items():
        if name.startswith("aif:workflow/"):
            expected = "8" if name == "aif:workflow/classic" else "6" if name in GATE_GRAPHS else "4"
            assert document["schema_version"] == expected, (name, document["schema_version"])
    # A project step inserted into the root may write outside (the pilot's tests
    # raise a Docker stack), and it can declare that only under a policy that
    # admits external_write: 4.0.0 does, 3.0.0 did not.
    for name, document in documents.items():
        if name.startswith("aif:workflow/"):
            assert (document["policy_ref"]["id"], document["policy_ref"]["version"]) == ("core:policy/local", "4.0.0"), (name, document["policy_ref"])
    # A Run that stopped resumes with this same workflow (0.13.61): no separate
    # continuation package, no program checking the tree.
    assert documents["aif:workflow/classic"]["resumable"] == {"from_outcomes": ["partial", "rejected"], "from_cancelled": True}, documents["aif:workflow/classic"].get("resumable")
    # A guard on someone else's regression, not on this package: the compiler
    # requires the full verdict set itself, so no edit here can make this fire
    # first — a cutting pass confirmed it catches nothing the engine lets
    # through. It is kept for the day the engine relaxes the requirement, and
    # then its silence over all the months before is what it was written for.
    for workflow_id in ("aif:workflow/verify-once", "aif:workflow/review-once", "aif:workflow/classic"):
        for name, stage in documents[workflow_id]["definition"]["stages"].items():
            if stage["kind"] != "step":
                continue
            answered = set(stage["on"]) | set(stage.get("impossible_verdicts", []))
            assert answered == set(STEP_VERDICTS), (workflow_id, name, stage)
    # A loop that keeps turning after the answer is known spends rounds it
    # cannot win, so the gate declares whether one more could change anything
    # and the two loops branch on it.
    # `blocking_owner_only` implies `blocking`, so both branches are true at once
    # and only the order separates them. `first_match` stops at the first branch
    # that is not false and keeps the declared order, so the owner branch has to
    # stand first; under `exclusive` the same pair is an error rather than a
    # choice, which is what once made `owner-decides` unreachable.
    for workflow_id, stage in (("aif:workflow/verify-once", "verify"), ("aif:workflow/review-once", "review")):
        assert documents[workflow_id]["definition"]["stages"][stage]["on"]["needs_revision"] == "decide", (workflow_id, documents[workflow_id]["definition"]["stages"][stage])
        choice = documents[workflow_id]["definition"]["stages"]["decide"]
        assert choice["selection"] == "first_match", choice
        branches = {branch["id"]: branch for branch in choice["branches"]}
        assert [branch["id"] for branch in choice["branches"]] == ["owner", "blocking"], (workflow_id, choice["branches"])

        def constrains(predicate, pointer, value):
            for clause in predicate.get("args", [predicate]):
                reference = clause.get("left", {}).get("ref", {})
                if reference.get("stage_id") == stage and reference.get("port") == "gate" and reference.get("pointer") == pointer:
                    if clause["op"] == "eq" and clause["right"]["value"] is value:
                        return True
            return False

        assert constrains(branches["owner"]["predicate"], "/blocking_owner_only", True), branches["owner"]
        assert constrains(branches["blocking"]["predicate"], "/blocking", True), branches["blocking"]
    for gate in GATE_STEPS:
        assert documents[gate]["outputs"]["gate"]["required_for"] == ["pass", "needs_revision", "blocked"], gate
    # A gate that could not judge the work ends the Run with its gate in front
    # of the developer: no fix round, which would have nothing to fix, and no
    # loop back onto the stage, which would burn the budget while the
    # dependency stays down and then blame the budget.
    for workflow_id, stage in (("aif:workflow/verify-once", "verify"), ("aif:workflow/review-once", "review"), ("aif:workflow/classic", "security")):
        stages = documents[workflow_id]["definition"]["stages"]
        target = stages[stages[stage]["on"]["blocked"]]
        assert target["kind"] == "finish", (workflow_id, target)
        assert "gate" in target.get("output_bindings", {}), (workflow_id, target)

    # What warmup distilled has to reach the steps that plan and build, or the
    # step that produced it is a session spent on nothing.
    for step_id in ("aif:step/plan", "aif:step/improve", "aif:step/implement"):
        assert "handoff" in documents[step_id]["inputs"], step_id
    # Taking a refinement changes what the Run was planned to build, so no policy
    # answers this one: an unattended Run is covered by the owner sealing an
    # answer at start. Relabelling it ordinary and automatic would buy the night
    # by dropping the same guard on every attended Run.
    improve = catalog["improve_apply"]
    assert not improve["automatic"] and improve["sensitivity"] == "scope-changing" and "recommendation" not in improve, improve

    # No step here carries a work deadline. The hour a v5 step inherited is far
    # under the Runs this route does, and thirty days used to stand in for a
    # word the schema did not have; 0.12.8 gave it one, so the number is gone
    # rather than raised. Declaring it is what puts a step on StepDefinition v7;
    # a gate that promises its output on `blocked` is lifted to v10.
    for step in (item for name, item in documents.items() if name.startswith("aif:step/")):
        # security reads the Run's tree without the right to write it: v13.
        expected = "13" if step["id"] == "aif:step/security" else "10" if step["id"] in GATE_STEPS else "8" if step["id"] in READ_STEPS else "7"
        assert step["schema_version"] == expected, (step["id"], step["schema_version"])
        assert step["session_limits"]["active_timeout_ms"] is None, step["id"]
        assert step["session_limits"]["decision_wait_timeout_ms"] is None, step["id"]
    for step_id in PLAN_STEPS:
        step = documents[step_id]
        capture = step["workspace_trees"][0]["capture"]
        assert capture["kind"] == "exact_file" and capture["path"] == ".ai-factory/PLAN.md", step_id
    assert "plan" not in documents["aif:step/plan"]["inputs"], "aif-plan must create, not consume, the first native plan"
    for step_id in ("aif:step/improve", "aif:step/implement"):
        binding = documents[step_id]["workspace_trees"][0]
        assert binding["input_port"] == "plan" and binding["output_port"] == "plan", step_id
    # The gates get the plan laid out where the pinned skill looks for it, and
    # nothing back: the implement step's capture had taken it out of the tree,
    # and until 1.38.0 verify judged "what the plan promised" from whatever the
    # host session still remembered. No output port, so nothing is captured.
    for step_id in READ_STEPS:
        binding = documents[step_id]["workspace_trees"][0]
        assert binding["input_port"] == "plan" and "output_port" not in binding, (step_id, binding)
        assert binding["capture"] == documents["aif:step/implement"]["workspace_trees"][0]["capture"], step_id
    for step_id, primary, upstream in (
        ("aif:step/plan", "aif:context/aif-plan-bridge", "aif:context/aif-plan"),
        ("aif:step/implement", "aif:context/aif-implement-bridge", "aif:context/aif-implement"),
        ("aif:step/commit", "aif:context/aif-commit-bridge", "aif:context/aif-commit"),
    ):
        step = documents[step_id]
        assert step["instructions_ref"]["id"] == primary and [ref["id"] for ref in step["context_refs"]] == [upstream], step_id

    stages = lambda workflow_id: documents[workflow_id]["definition"]["stages"]
    for workflow_id in ("aif:workflow/improve-batch", "aif:workflow/improve-series"):
        assert stages(workflow_id)["improve"]["next_bindings"]["plan"]["from"] == "iteration_output", workflow_id
    root_stages = stages("aif:workflow/classic")
    assert root_stages["warmup"]["on"]["pass"] == "plan"
    assert root_stages["improve"]["workflow_ref"]["id"] == "aif:workflow/improve-or-pass"
    for stage, step_id in (("security", "aif:step/security"), ("commit", "aif:step/commit")):
        assert root_stages[stage]["step_ref"]["id"] == step_id, stage
    # Review is a bounded loop, not a single step: it reviews, fixes what blocks
    # and reviews again, and an exhausted limit is still reported honestly.
    # The implementation a stage reads is the one the stage before it returned.
    # A live Run found the alternative: every stage after a gate read the
    # implement step's artifact, so a fix round's commit reached neither review
    # nor the final output, and the Run named a head two commits behind its
    # tree. The gates are called on every path — their batches pass the input
    # through when switched off — which is what makes this chain bindable.
    def reads_implementation_from(stage_name):
        binding = root_stages[stage_name]["input_bindings"]["implementation"]
        assert binding["from"] == "stage_output" and binding["port"] == "implementation", (stage_name, binding)
        return binding["stage_id"]

    assert reads_implementation_from("verify") == "implement"
    assert reads_implementation_from("security") == "verify"
    assert reads_implementation_from("review") == "verify"
    assert reads_implementation_from("commit") == "review"
    # Both gates judge against the plan implement handed back — the capture
    # taken after implementation, which is what the skill would have read from
    # the tree — not the one improve accepted before any code was written.
    for gate in ("verify", "review"):
        binding = root_stages[gate]["input_bindings"]["plan"]
        assert binding["from"] == "stage_output" and binding["port"] == "plan" and binding["stage_id"] == "implement", (gate, binding)
    assert root_stages["done"]["output_bindings"]["implementation"]["stage_id"] == "commit"
    for gate in ("verify", "review"):
        batch = stages(f"aif:workflow/{gate}-batch")
        assert batch["choose"]["default"] == "unchanged" and batch["unchanged"]["outcome"] == "succeeded", gate
        assert batch["unchanged"]["output_bindings"]["implementation"]["from"] == "workflow_input", gate
    assert root_stages["review"]["workflow_ref"]["id"] == "aif:workflow/review-batch"
    assert root_stages["review"]["on"] == {"succeeded": "commit", "partial": "fix-after-review", "no_work": "abandoned"}
    assert root_stages["verify"]["workflow_ref"]["id"] == "aif:workflow/verify-batch"
    assert root_stages["verify"]["on"] == {"succeeded": "choose-security", "partial": "fix-after-verify", "no_work": "abandoned"}
    for terminal in ("fix-after-review", "fix-after-verify"):
        assert root_stages[terminal]["outcome"] == "partial", terminal
    for decision, terminal in (("security-decision", "fix-after-security"),):
        assert root_stages[decision]["branches"][0]["next"] == terminal and root_stages[terminal]["outcome"] == "partial", decision
    for workflow_id, input_name in (
        ("aif:workflow/improve-or-pass", "improve_enabled"),
        ("aif:workflow/verify-batch", "verify_enabled"),
        ("aif:workflow/classic", "security_enabled"),
        ("aif:workflow/review-batch", "review_enabled"),
    ):
        assert documents[workflow_id]["inputs"][input_name]["configuration"]["default"] is False, (workflow_id, input_name)
    assert stages("aif:workflow/improve-batch")["improve"]["on_complete"]["no_work"] == "stopped"
    assert documents["aif:workflow/improve-batch"]["inputs"]["improve_round_limit"]["configuration"]["default"] == 2
    assert documents["aif:workflow/improve-series"]["inputs"]["improve_batch_limit"]["configuration"]["default"] == 2
    for workflow_id, workflow in documents.items():
        if workflow_id.startswith("aif:workflow/"):
            assert '"kind":"parallel"' not in json.dumps(workflow, separators=(",", ":")), workflow_id
    for step_id in ("aif:step/verify", "aif:step/security", "aif:step/review", "aif:step/review-challenge"):
        assert documents[step_id]["effects"]["class"] == "none", step_id
    # A step that changes nothing can be run again exactly as it was run the
    # first time, and 0.13.34 lets a graph give such a step a retry budget for
    # technical failures. A step that writes cannot claim that: a second edit
    # by a model over a half-finished first one is not the first run, and the
    # compiler would accept the claim, so this is where it is held.
    for step in (item for name, item in documents.items() if name.startswith("aif:step/")):
        expected = "pure" if step["effects"]["class"] == "none" else "never"
        assert step["effects"]["retry_class"] == expected, (step["id"], step["effects"])
    # The package now runs /aif-fix, but only inside the bounded review loop and
    # never as a gate's own doing: a gate that could fix what it found would be
    # marking its own work.
    assert documents["aif:step/fix"]["effects"]["class"] == "workspace_write"
    for gate in ("verify", "review"):
        assert set(stages(f"aif:workflow/{gate}-once")) >= {gate, "fix", "clean", "fixed", "unresolved"}, gate
        assert stages(f"aif:workflow/{gate}-batch")["round"]["continue_on"] == ["partial"], gate
        assert stages(f"aif:workflow/{gate}-batch")["exhausted"]["outcome"] == "partial", "an exhausted limit stays honest"
    # A second reviewer reads the change first, in a session of its own, and the
    # review step checks what it found: the round has one gate document, written
    # by the reader who verified everything in it, so the challenger's output is
    # findings and never a gate, and blocking is decided once.
    once = stages("aif:workflow/review-once")
    assert documents["aif:workflow/review-once"]["definition"]["entry"] == "challenge", documents["aif:workflow/review-once"]["definition"]["entry"]
    assert once["challenge"]["step_ref"]["id"] == "aif:step/review-challenge" and once["challenge"]["on"]["pass"] == "review", once["challenge"]
    challenge_binding = once["review"]["input_bindings"]["challenge"]
    assert challenge_binding["from"] == "stage_output" and challenge_binding["stage_id"] == "challenge" and challenge_binding["port"] == "challenge", challenge_binding
    challenger = documents["aif:step/review-challenge"]
    assert set(challenger["outputs"]) == {"challenge"} and "gate" not in challenger["outputs"], challenger["outputs"]
    assert challenger["outputs"]["challenge"]["required_for"] == ["pass", "needs_revision"], challenger["outputs"]["challenge"]

    for profile, expected in PROFILE_CAPTURES.items():
        _, profiled = compile_package(binary, authority, repository, "aif-classic", root / f"classic-{profile}", profile=profile)
        for step_id in PLAN_STEPS + READ_STEPS:
            capture = profiled[step_id]["workspace_trees"][0]["capture"]
            for key, value in expected.items():
                assert capture.get(key) == value, (profile, step_id, capture)
    refused = run(binary, "--project", authority, "project", "compile", "--repository", repository, "--package", "aif-classic", "--host", "codex-cli", "--package-profile", "nondefault", "--output", root / "classic-invalid", expect_ok=False)
    assert "project_compile_unknown_profile" in refused, refused
    assert not (root / "classic-invalid").exists()
    assert "profile: fast" in extend_path.read_text(), "per-Run profile compilation must not rewrite extend.yaml"
    extend_path.write_text(reviewed_extend)
    for host in HOSTS:
        compile_package(binary, authority, repository, "aif-classic", root / f"classic-{host}", host=host)
    return len(documents)


def by_reference_id(value):
    """The same document with every compiled reference reduced to the id it names."""
    if isinstance(value, dict):
        if {"id", "version", "digest"} <= set(value):
            return value["id"]
        return {key: by_reference_id(item) for key, item in value.items()}
    if isinstance(value, list):
        return [by_reference_id(item) for item in value]
    return value


def check_profiled(binary, authority, repository, root):
    """aif-profiled is aif-classic derived by tools/derive_profiled.py: the same
    route with every step declaring the model profile it wants. The derivation
    itself is held by test_folders.py; what is read here is what the compiler
    made of it."""
    sys.path.insert(0, str(ROOT / "tools"))
    from derive_profiled import PROFILES, FRESH_SESSION  # noqa: E402
    # Profiled is standalone: package-local context.source must resolve without
    # an installed classic folder beside it.
    classic = repository / ".prifly" / "workflows" / "aif-classic"
    detached = root / "classic-not-installed"
    profile_path = repository / ".prifly" / "project.yaml"
    original_profile = profile_path.read_text()
    standalone_profile, removed = re.subn(r"(?m)^  aif-classic:\n(?:    .*\n)+", "", original_profile)
    assert removed == 2, "remove both classic package and launch for standalone fixture"
    classic.rename(detached)
    try:
        profile_path.write_text(standalone_profile)
        result, documents = compile_package(binary, authority, repository, "aif-profiled", root / "profiled")
    finally:
        profile_path.write_text(original_profile)
        detached.rename(classic)
    assert result["package"]["id"] == "aif-profiled:package/classic", result["package"]
    classic_result, classic = compile_package(binary, authority, repository, "aif-classic", root / "classic-for-profiled")
    assert len(result["components"]) == len(classic_result["components"]), (len(result["components"]), len(classic_result["components"]))
    steps = {name: item for name, item in documents.items() if name.startswith("aif-profiled:step/")}
    assert sorted(steps) == sorted(f"aif-profiled:step/{name}" for name in PROFILES), sorted(steps)
    for name, (requested, reason) in PROFILES.items():
        step = steps[f"aif-profiled:step/{name}"]
        # Declaring a profile is what puts a step on StepDefinition v9; a step
        # that lost its profile would compile fine one revision lower. A gate
        # that promises its output on `blocked` sits one higher, on v10.
        expected = "13" if name == "security" else "10" if f"aif:step/{name}" in GATE_STEPS else "9"
        assert step["schema_version"] == expected, (step["id"], step["schema_version"])
        assert step["model_profile"] == {"requested": requested, "reason": reason}, (step["id"], step["model_profile"])
        # Everything else is the classic step under another name. A compiled
        # reference carries the build's own key and digest, so refs are
        # compared by the component they name.
        twin = classic[f"aif:step/{name}"]
        for field in ("inputs", "outputs", "effects", "workspace_trees", "session_limits"):
            assert by_reference_id(step.get(field)) == by_reference_id(twin.get(field)), (step["id"], field)
    for bridge, step_name in FRESH_SESSION.items():
        assert steps[f"aif-profiled:step/{step_name}"]["instructions_ref"]["id"] == f"aif-profiled:context/{bridge}", step_name
    # The route is the classic route: the same stages bound the same way.
    for workflow_id, document in documents.items():
        if workflow_id.startswith("aif-profiled:workflow/"):
            twin_id = workflow_id.replace("aif-profiled:", "aif:")
            assert sorted(document["definition"]["stages"]) == sorted(classic[twin_id]["definition"]["stages"]), workflow_id
    questionnaire = run(binary, "--project", authority, "project", "questionnaire", "--repository", repository, "--package", "aif-profiled")
    assert {state["id"]: state["phase"] for state in questionnaire["decision_states"]} == CLASSIC_DECISIONS, questionnaire["decision_states"]
    return len(documents)


def check_fanout(binary, authority, repository, root):
    result, documents = compile_package(binary, authority, repository, "aif-fanout", root / "fanout")
    assert result["package"]["version"].startswith("0.0.0-b2."), result["package"]
    assert result["package"]["id"] == "aif:package/fanout", result["package"]
    stages = documents["aif:workflow/fanout"]["definition"]["stages"]
    assert stages["improve"]["on"]["no_work"] == "abandoned"
    assert stages["abandoned"]["outcome"] == "rejected"
    improve_pass = json.dumps(documents["aif:workflow/improve-pass"], separators=(",", ":"))
    assert '"kind":"parallel"' in improve_pass and "opus" not in improve_pass and "sonnet" not in improve_pass
    for step in (item for name, item in documents.items() if name.startswith("aif:step/")):
        expected = "pure" if step["effects"]["class"] == "none" else "never"
        assert step["effects"]["retry_class"] == expected, (step["id"], step["effects"])
    return len(documents)


def main():
    if not __debug__:
        raise RuntimeError("Verification requires enabled Python assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True, type=Path)
    args = parser.parse_args()
    binary = args.binary.resolve(strict=True)
    with tempfile.TemporaryDirectory(prefix="prifly-aif-") as temporary:
        root = Path(temporary)
        repository, authority = prepare_repository(binary, root)
        try:
            before = run(binary, "--project", authority, "package", "list")
            components_read = check_classic(binary, authority, repository, root)
            components_read += check_fanout(binary, authority, repository, root)
            components_read += check_profiled(binary, authority, repository, root)
            from fix_contract import check_fix
            components_read += check_fix(binary, authority, repository, root)
            from evidence_contract import check_evidence
            components_read += check_evidence(binary, authority, repository, root)
            from product_contract import check_product
            components_read += check_product(binary, authority, repository, root)
            from feature_contract import check_feature
            components_read += check_feature(binary, authority, repository, root)
            from test_audit_contract import check_test_audit
            components_read += check_test_audit(binary, authority, repository, root)
            after = run(binary, "--project", authority, "package", "list")
            assert before == after, "compile must not import or trust a package"
        finally:
            # No Run was started here, but `project init` registered the authority
            # all the same; the entry outlives the directory unless its creator
            # removes it. One is this fixture's own; zero would mean the engine
            # stopped registering, or this stopped reading the right registry.
            forgotten = forget_authority(authority)
            assert forgotten == 1, f"expected to remove this fixture's one registry entry, removed {forgotten}"
    # The compensation is gone, so what is counted now is that nobody reintroduces
    # a deadline: a step that names a number instead of null is the debt coming
    # back, and it would otherwise pass every assertion above by never compiling
    # into this fixture's packages.
    steps = sorted(ROOT.glob("*/steps/*.yaml"))
    # A guard that finds nothing to look at passes for the wrong reason. The
    # pilot lost half a day to one of these: it read a directory that had been
    # deleted and reported zero problems out of zero measurements.
    assert steps, f"no step files under {ROOT}: this guard measured nothing"
    timed = sorted(path.relative_to(ROOT).as_posix() for path in steps
                   if "active_timeout_ms" in path.read_text() and not re.search(r'active_timeout_ms["\']?\s*:\s*null\b', path.read_text()))
    assert not timed, f"these steps declare a work deadline again: {timed}"
    version = run(binary, "version")
    # A report that names only the version cannot tell two assets of one tag
    # apart, nor a rebuilt one from the original; the digest pins the file that
    # actually ran. The counts say how much was read, so a later run that reads
    # less is visible without anyone cutting anything out.
    print(json.dumps({
        "outcome": "passed",
        "prifly": version["version"],
        "binary_sha256": "sha256:" + hashlib.sha256(binary.read_bytes()).hexdigest(),
        "platform": f"{platform.system().lower()}/{platform.machine()}",
        "packages": list(PACKAGES),
        "components_read": components_read,
        "steps_read": len(sorted(ROOT.glob("*/steps/*.yaml"))),
        "registry_entries_removed": forgotten,
    }))


if __name__ == "__main__":
    main()
