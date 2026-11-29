# Unified composition on released Pri-Fly v0.13.98

This example uses UI/UX 3.0.0 and the [shared schemas 2.0.0](../../contracts/README.md).
Use the same checkout for packages, schemas and tools.

| Recipe | Inputs | Entry point |
| --- | --- | --- |
| Public configure → quality | Configuration | The composed UI/UX launch below |
| Nested measurements | Task and implementation | Classic, Profiled or Fix extension point |
| Public review-for-change inside Fix | Full task, implementation and configuration | [Fix before-quality](../fix-uiux/README.md) |

## Public UI/UX components

`aif-ui-ux` folder `/3` publishes the `configure` Step and the `quality` workflow.
The standalone launch remains available. This example imports those components
through `/5`; it does not copy the provider's private stages or programs.

Set the absolute paths below. `REPOSITORY` is an initialized Git project with
its project profile and real host skills. `AUTHORITY` is its existing authority.
`WORKFLOW_SOURCE` is a separate checkout of the exact source above. Choose a fresh
`SCRATCH` directory. Supply the project's real configuration and executable bindings.

```sh
PRIFLY_BIN=/absolute/path/to/prifly-v0.13.98
REPOSITORY=/absolute/project
AUTHORITY=/absolute/authority
WORKFLOW_SOURCE=/absolute/prifly-aif-workflows-source
SCRATCH=/absolute/fresh-scratch
CONFIGURATION=/absolute/configuration.json
mkdir -p "$SCRATCH"

"$PRIFLY_BIN" project workflows add StenHigh/prifly-aif-workflows \
  --path aif-ui-ux --ref 72eb8861263d15079d767c6c6106e8c240f738d0 --repository "$REPOSITORY"
python3 "$WORKFLOW_SOURCE/tools/install_composition_contracts.py" \
  --binary "$PRIFLY_BIN" --project "$AUTHORITY"
python3 "$WORKFLOW_SOURCE/examples/unified-composition/setup.py" \
  --repository "$REPOSITORY"
```

Review and commit the generated package and profile changes. Ensure the project
is clean before preparing a worktree Run. Configure the package's Python
executable and environment sources before prepare, as described in the UI/UX README.

```sh
"$PRIFLY_BIN" --project "$AUTHORITY" project compile \
  --repository "$REPOSITORY" --package ui-ux-composed --host codex-app \
  --output "$SCRATCH/compiled"
"$PRIFLY_BIN" --project "$AUTHORITY" project questionnaire \
  --repository "$REPOSITORY" --launch ui-ux-composed --host codex-app \
  --workspace worktree --input configuration="$CONFIGURATION" \
  --allow-execution --prepare --json > "$SCRATCH/prepare.json"
cat "$SCRATCH/prepare.json"
```

`configuration.json` follows `aif-ui-ux/schemas/configuration.yaml`: task/candidate
basis, explicit applicability, requiredness, viewports, scenarios and an owned
environment contract. It is project input, not a universal default.

Review the complete summary and its execution effects. Set `REVIEW_DIGEST` to
its exact `review_digest`. Then start with the same inputs and options:

```sh
REVIEW_DIGEST='sha256:REPLACE_WITH_REVIEWED_PREPARE_DIGEST'
"$PRIFLY_BIN" --project "$AUTHORITY" project start \
  --repository "$REPOSITORY" --launch ui-ux-composed --host codex-app \
  --workspace worktree --input configuration="$CONFIGURATION" \
  --allow-execution --expected-launch-digest "$REVIEW_DIGEST" --json \
  > "$SCRATCH/start.json"
cat "$SCRATCH/start.json"
```

For a supported stopped Run, take its actual ID from `start.json`. Prepare a
continuation with the same launch and no new configuration input:

```sh
RUN_ID='run:REPLACE_WITH_ACTUAL_SOURCE_RUN_ID'
"$PRIFLY_BIN" --project "$AUTHORITY" project continue \
  --repository "$REPOSITORY" --launch ui-ux-composed --source-run "$RUN_ID" \
  --host codex-app --allow-execution --prepare --json > "$SCRATCH/continue.json"
cat "$SCRATCH/continue.json"
```

Review the recovery frontier, inherited prefix and effects. Set the new top-level
digest and continue:

```sh
CONTINUE_DIGEST='sha256:REPLACE_WITH_REVIEWED_CONTINUE_DIGEST'
"$PRIFLY_BIN" --project "$AUTHORITY" project continue \
  --repository "$REPOSITORY" --launch ui-ux-composed --source-run "$RUN_ID" \
  --host codex-app --allow-execution --expected-launch-digest "$CONTINUE_DIGEST" --json
```

This root can replay its quality Call from a supported accepted prefix.
A nested resume stage is not supported. A genuine empty-prefix or freshness
refusal remains a refusal; do not substitute a different launch to bypass it.

```text
shared schemas → configure (public Step) → quality (public Call)
                                              ↓
                               capture → environment → UI → UX
                                              ↓
                                    evaluate → release → finalize
```

## Nested measurement points

Classic/profiled expose `before-verify` and `before-review` inside each repeat
body. Fix exposes `before-build`, `before-quality` and output-free `after-commit`. Their
`extension-points.yaml` owns anchors, routes, input bindings and consumers.
The project writes only `extend.yaml` and `project/**`:

```yaml
authoring: prifly-extension/5
extensions:
  - id: project-measurement
    point: before-verify
    step: measurement
    output_bindings:
      verify-implementation: implementation
      fix-implementation: implementation
      clean-implementation: implementation
```

A project Step that consumes the task from these points binds it to `{{schema_task}}`.
The project Step binds `implementation` to `{{contract_schema_implementation}}`
and emits that same schema on every success path. It preserves original report
refs and appends newly published report refs. Each ordinary ArtifactRef has
`artifact_id`, integer `revision` and `digest`. A ref does not attest applicability
or success. The project declares provisioning effects separately from read-only
readers. Omit the implementation or set `enabled: false` for passthrough.

Runnable bounded native checks against the actual shipping workflows:

```sh
python3 -B tests/probes/unified_measurement.py --binary "$PRIFLY_BIN" \
  --package aif-classic --case repair --report /absolute/scratch/classic.json
python3 -B tests/probes/unified_measurement.py --binary "$PRIFLY_BIN" \
  --package aif-profiled --case repair --report /absolute/scratch/profiled.json
python3 -B tests/probes/unified_fix_measurement.py --binary "$PRIFLY_BIN" \
  --case repair --report /absolute/scratch/fix.json
```

These checks run real regression commands, Git changes, native Runs and artifact
exports. Their host assessments are scripted. Actual browser/live reader and
private consumer results are recorded separately in the change evidence.

## Task-aware acceptance Call

`aif-ui-ux` also publishes `review-for-change` and its `before-applicability`
point. The Call receives the original `task`, the fresh `implementation` carrier
and optional project `configuration`. A fresh read-only reader judges actual
code and callers, including server-rendered UI. A guard binds that judgement to
the task digest and a fresh Git candidate. Wrong-task or stale judgements create
a new `unknown` assessment; the original report remains unchanged.

```text
project measurement → capture → applicability → guard
                                                ├ required → configuration → quality
                                                ├ not-required → succeeded (no browser Attempts)
                                                └ unknown → partial (no browser Attempts)
```

Required review without a valid frontend configuration returns partial/blocked.
An unavailable browser cannot become not-required. `implementation.reports`
retains the original judgement, the guard assessment and any actual UI/UX reports.
Not-required means browser acceptance does not apply; it never means a browser passed.

Use [the Fix recipe](../fix-uiux/README.md) to call this export at `before-quality`.
A single project Step publishes the same task bytes under
`aif-product:schema/review-task@1.0.0`. The report keeps the source task digest.

For a standalone composition probe use `setup.py --applicability`. The root
accepts a task file in the shared review-task schema, an implementation file,
and an optional configuration file.

Use the repository probe to check the imported workflow:

```sh
python3 -B tests/probes/product_check.py --binary "$PRIFLY_BIN" --applicability --case backend
```

Other probe cases cover `pass`, `unknown`, `wrong-task` and `missing-configuration`.
The probe scripts the applicability decision. Test a real browser with the project's
environment and readers. Continue an embedded review through a supported root
frontier of the consuming workflow, as shown in the Fix recipe.
