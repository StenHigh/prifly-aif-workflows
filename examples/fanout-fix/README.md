# Самостоятельный Fanout и Fix

Fanout 2.0.0 запускает два ракурса ревью для готового JSON-плана. Используйте Pri-Fly 0.13.98, Git-проект с начальным коммитом и skill `aif-improve` для выбранного host.

```text
JSON-план → coverage + risk → join → выбор и применение → JSON-план
                               └─ оба ракурса приняли план → исходный JSON-план
```

## Подготовить Fanout

Подставьте пути к исполняемому файлу Pri-Fly, checkout кандидата, Git-проекту и каталогу его состояния. `SCRATCH` — новый каталог вне Git-проекта.

```bash
BIN=/absolute/path/to/prifly-v0.13.98
SOURCE=/absolute/path/to/aif-workflows
PROJECT=/absolute/path/to/project
AUTHORITY=/absolute/path/to/project-authority
SCRATCH=/absolute/path/to/new-scratch
REF=$(git -C "$SOURCE" rev-parse HEAD)
mkdir -p "$SCRATCH"
# Только для нового проекта Pri-Fly.
"$BIN" project init --repository "$PROJECT" --state-root "$AUTHORITY" --host codex-cli
"$BIN" --project "$AUTHORITY" project workflows add "$SOURCE" \
  --path aif-fanout --name aif-fanout --ref "$REF" --repository "$PROJECT"
cp "$SOURCE/examples/fanout-fix/plan.json" "$SCRATCH/plan.json"
"$BIN" --project "$AUTHORITY" project compile --repository "$PROJECT" \
  --package aif-fanout --host codex-cli --output "$SCRATCH/compiled"
```

Замените описание и шаги в `plan.json` своим планом. Сохраните установку и skills в Git перед запуском с `--workspace worktree`.

## Просмотреть и запустить

```bash
LAUNCH=(--repository "$PROJECT" --launch aif-fanout --host codex-cli
  --workspace worktree --input "plan=$SCRATCH/plan.json")
"$BIN" --project "$AUTHORITY" project questionnaire "${LAUNCH[@]}" --prepare --json
REVIEW_DIGEST=sha256:REPLACE_WITH_REVIEWED_DIGEST
"$BIN" --project "$AUTHORITY" project start "${LAUNCH[@]}" \
  --expected-launch-digest "$REVIEW_DIGEST" --json
```

Скопируйте полный `review_digest` из preview. При остановке выбора или применения Fanout возвращает `rejected` без плана. Для повторной попытки выполните новый prepare/start. Fanout запускается отдельно с JSON-планом.

## Запустить Fix

Для самостоятельного Fix 3.2.0 используйте [команды prepare, start и continue](../task-description-limit/README.md#самостоятельный-fix). Здесь также есть [короткая задача Fix](task.json). Для подключения UI/UX используйте [отдельный opt-in пример](../fix-uiux/README.md).
