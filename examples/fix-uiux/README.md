# Публичный UI/UX внутри Fix

Этот пример подключает UI/UX к `before-quality` в Fix 3.2.0. Он использует UI/UX 3.0.0 и общие схемы 2.0.0 из того же коммита. Проверенная версия Pri-Fly — `0.13.98`.

```text
Задача Fix → prepare-uiux → публичный review-for-change → штатные проверки Fix
                    │                       │
           та же контрольная сумма   отчёты в implementation.reports
```

Проектный шаг `prepare-uiux` передаёт те же байты через общую схему `review-task`. Отчёт применимости сохраняет контрольную сумму исходной задачи. Предел описания задаёт `compile-values.yaml` установленного Fix. Публичный UI/UX использует полный текст.

`not-required` сразу передаёт кандидат штатным проверкам. `required` запускает проверку в настроенной среде. Частичный исход или ошибка останавливает текущий раунд Fix. При повторном раунде UI/UX получает текущий кандидат.

## Подготовить проект

Подставьте абсолютные пути. `SOURCE` — checkout с коммитом, который содержит пример. `PROJECT` — Git-проект с начальным коммитом и skills AI Factory для `codex-cli`. `AUTHORITY` — каталог состояния этого проекта.

```bash
BIN=/absolute/path/to/prifly-v0.13.98
PYTHON_BIN=/absolute/path/to/python3
SOURCE=/absolute/path/to/aif-workflows
PROJECT=/absolute/path/to/project
AUTHORITY=/absolute/path/to/project-authority
SCRATCH=/absolute/path/to/new-scratch
REF=$(git -C "$SOURCE" rev-parse HEAD)
mkdir -p "$SCRATCH"

# Только для проекта без конфигурации Pri-Fly.
"$BIN" project init --repository "$PROJECT" --state-root "$AUTHORITY" --host codex-cli

for package in aif-fix aif-ui-ux; do
  "$BIN" --project "$AUTHORITY" project workflows add "$SOURCE" \
    --repository "$PROJECT" --path "$package" --name "$package" --ref "$REF"
done
python3 -B "$SOURCE/tools/install_composition_contracts.py" --binary "$BIN" --project "$AUTHORITY"
```

Для самостоятельного Fix используйте `aif-fix` без следующего подключения. Для типового запуска см. [пример задачи Fix](../task-description-limit/README.md#самостоятельный-fix).

## Подключить UI/UX

Для чистой установки используйте готовый `extend.yaml`. В настроенном проекте перенесите его `imports`, `references`, `execution_bindings` и одну запись `extensions` в существующий файл. У `before-quality` может быть одна активная вставка.

```bash
EXAMPLE="$SOURCE/examples/fix-uiux"
FIX="$PROJECT/.prifly/workflows/aif-fix"
cp "$EXAMPLE/extend.yaml" "$FIX/extend.yaml"
mkdir -p "$FIX/project"
cp -R "$EXAMPLE/project/." "$FIX/project/"
cp "$SOURCE/aif-ui-ux/examples/configuration.json" "$FIX/project/files/uiux-configuration.json"
cp "$SOURCE/examples/task-description-limit/compile-values.yaml" "$FIX/project/compile-values.yaml"

"$BIN" --project "$AUTHORITY" project local set --repository "$PROJECT" \
  --allow-executable "python=$PYTHON_BIN"
```

В `uiux-configuration.json` задайте свой сервер, браузер, операции, сценарии и условия приёмки. Значения `fixture` описывают стенд. `prepare-uiux` подставляет `base_commit` Fix в запросы UI и UX. Настройку среды см. в [контракте среды](../../docs/product-review-environment.md).

Используйте значение `32000` из `compile-values.yaml` для опубликованной длинной задачи. Просмотрите изменения перед коммитом. Worktree запуска читает эту конфигурацию из Git.

```bash
git -C "$PROJECT" status --short -- .prifly
git -C "$PROJECT" add -- .prifly
git -C "$PROJECT" commit --only -m 'Connect public UI/UX to Fix' -- .prifly
```

## Собрать и запустить

Для длинной проверки используйте готовый `fix-task.json` с 16 557 символами. Для реальной задачи подставьте путь к вашему JSON. Укажите команды проекта в `short_checks`. Ответ `fix_plan_execution=true` разрешает выполнить созданный Fix plan.

```bash
TASK="$SOURCE/examples/task-description-limit/fix-task.json"
"$BIN" --project "$AUTHORITY" project compile --repository "$PROJECT" \
  --package aif-fix --host codex-cli --package-profile default --output "$SCRATCH/compiled"

LAUNCH=(--repository "$PROJECT" --launch aif-fix --host codex-cli --workspace worktree
  --package-profile default --input "task=$TASK" --allow-execution
  --preflight-answer 'short_checks=""' --preflight-answer 'gate_warnings="ignore"'
  --runtime-answer fix_plan_execution=true)
"$BIN" --project "$AUTHORITY" project questionnaire "${LAUNCH[@]}" --prepare --json
START_DIGEST=sha256:REPLACE_WITH_REVIEWED_LAUNCH_DIGEST
"$BIN" --project "$AUTHORITY" project start "${LAUNCH[@]}" --expected-launch-digest "$START_DIGEST" --json
```

Подставьте полный `review_digest` из `questionnaire`. Если профиль проекта задаёт имя worktree через отдельный JSON, добавьте его в `LAUNCH` через `--naming-input`.

## Продолжить поддерживаемый Run

При повторе корневой стадии `quality` Fix заново вызывает публичный UI/UX. Укажите ID Run, созданного с этой конфигурацией. Если настройка среды прервалась, сначала завершите заявленную процедуру восстановления среды.

```bash
SOURCE_RUN=run:REPLACE_WITH_SOURCE_RUN_ID
CONTINUE=(--repository "$PROJECT" --launch aif-fix --source-run "$SOURCE_RUN"
  --host codex-cli --allow-execution)
"$BIN" --project "$AUTHORITY" project continue "${CONTINUE[@]}" --prepare --json
CONTINUE_DIGEST=sha256:REPLACE_WITH_REVIEWED_CONTINUE_DIGEST
"$BIN" --project "$AUTHORITY" project continue "${CONTINUE[@]}" \
  --expected-launch-digest "$CONTINUE_DIGEST" --json
```

Скопируйте полный `review_digest` из подготовленного продолжения. Pri-Fly выбирает допустимую точку продолжения для исходного Run.

## Проверить через Pri-Fly

```bash
python3 -B "$SOURCE/tests/probes/fix_public_uiux.py" --binary "$BIN"
```

Проверка сравнивает байты исходной задачи и задачи UI/UX. Она экспортирует отчёты по их точным ссылкам. После `unknown` тест продолжает Run и доходит до запроса среды. Решение о применимости выдаёт тестовый сценарий.
