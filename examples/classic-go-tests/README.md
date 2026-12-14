# Отдельный запуск Classic с Go-тестами Core

Обычный [aif-classic](../task-description-limit/README.md) сохраняет переход `implement → verify` для `fast`, `full` и `ultra`.
Для пилота выберите отдельный запуск `classic-go-tests`. Он наследует Classic 3.8.1 и добавляет один корневой программный шаг.

```text
implement → tests ─┬─ passed → pass → verify → обычные проверки Classic
                   ├─ tests_failed → fail → abandoned → rejected
                   ├─ local_failed / cloud_failed → needs_revision → abandoned → rejected
                   ├─ отказ до отправки → ожидание в том же Run
                   └─ потеря ответа → recover → отчёт или uncertain
```

Core выбирает локальную машину, если ресурс `heavy` свободен и нагрузка допустима.
При занятом ресурсе или перегрузке Core проверяет разрешённый снимок, профиль CPU, баланс и бюджет.
Run, рабочая копия и управляющий агент остаются на исходной машине. Очередь пилот не поддерживает.
Проверки GitHub `verify` и `qualify` сохраняют собственные результаты.

## 1. Подготовить Core и Classic

Нужны Bash, Git, Python 3.12 с PyYAML, jq, Go и навыки AI Factory для `codex-cli`.
Локальный исполнитель требует Linux amd64, компилятор C (`cc`) и `make`.
Он загружает Go для версии из `go.mod` с `go.dev` и запускает `make test` с пустым кешем.
Нужен сетевой доступ к загрузкам Go и зависимостям модулей. Для снимка нужен доступ к GitHub.
До подготовки проверьте платформу и команды. Если проверка завершилась ошибкой, устраните причину до запуска.

```bash
(
  set -eu
  test "$(uname -s)" = Linux
  test "$(uname -m)" = x86_64
  for tool in git python3 jq go; do command -v "$tool"; done
  python3 -B -c 'import yaml'
  PATH=/usr/bin:/bin
  command -v cc
  command -v make
)
```

`SOURCE` указывает на [выпуск v1.63.0](../../docs/releases/v1.63.0.md) этого репозитория с примером. `PROJECT` указывает на целевой Git-проект Core.
`CORE` и `PRIVATE` задают новые каталоги вне проекта и каталога состояния Pri-Fly.

```bash
SOURCE=/absolute/path/to/aif-workflows-v1.63.0
PROJECT=/absolute/path/to/target-prifly
CORE=/absolute/path/to/pinned-core
PRIVATE=/absolute/path/to/private-pilot
SHA=86e54bfac963aa64be2a0eb851b8c4b88a001a43
mkdir -m 700 "$PRIVATE"
git init -q "$CORE"
git -C "$CORE" fetch --depth=1 https://github.com/StenHigh/prifly.git "$SHA"
git -C "$CORE" checkout --detach "$SHA"
BIN="$PRIVATE/prifly"
(cd "$CORE" && go build -o "$BIN" ./cmd/prifly)
"$BIN" capabilities --json | jq -e 'any(.profiles[].capabilities[]; . == "test_offload_admission")'
```

[Контракт Core](https://github.com/StenHigh/prifly/pull/92) проверен на этом SHA.
Без `test_offload_admission` установщик оставляет проект без изменений.
Для Pri-Fly 0.13.116 используйте обычный Classic без настроек пилота.

Пропустите `init` в существующем проекте. Пропустите `workflows add`, если Classic 3.8.1 уже установлен.

```bash
"$BIN" project init --repository "$PROJECT" --host codex-cli
"$BIN" project workflows add "$SOURCE" --path aif-classic --name aif-classic \
  --ref "$(git -C "$SOURCE" rev-parse HEAD)" --repository "$PROJECT"
AUTHORITY=/absolute/path/from-project-init
python3 -B "$SOURCE/tools/install_composition_contracts.py" --binary "$BIN" --project "$AUTHORITY"
python3 -B "$SOURCE/examples/classic-go-tests/setup.py" \
  --binary "$BIN" --repository "$PROJECT" --core "$CORE"
git -C "$PROJECT" status --short
```

`AUTHORITY` — значение `authority_root` из `.prifly/local.yaml`.
Установщик добавляет пакет и запуск в блочные словари `packages` и `launches` файла `.prifly/project.yaml`.
Он копирует три модуля из Git по фиксированному SHA. Повторная установка поверх существующего запуска запрещена.
[Расширение](classic-go-tests/extend.yaml) использует `prifly-extension/3`. В Core этого SHA проверка `/5` отклоняет `offload_stages`.
Установщик читает каталог Classic из `packages.aif-classic.source` в `.prifly/project.yaml`. Путь задают относительно корня проекта внутри `.prifly`.
Для перенесённого Classic заранее проверьте пути к каталогу решений в `workflow.yaml` и к инструкции в `contexts/aif-verify-bridge.yaml`.
Установщик сохраняет лимит и стадии `heavy`. Сначала он ищет ресурс в `extend.yaml` выбранного каталога, затем в подключённых файлах от последнего к первому.
При изменении настроек Classic сверяйте список стадий и лимит в расширении пилота.
Убедитесь, что переход `implement → verify` и имя `tests` свободны. Сохраните навыки хоста в Git.
Проверьте изменения перед коммитом. Оставьте `local.yaml` вне Git.

Только для новой установки Classic по команде `workflows add` выше добавьте файлы базового пакета.

```bash
git -C "$PROJECT" add -- .prifly/workflows/aif-classic
```

Для обоих вариантов добавьте профиль проекта и пилот. Существующий Classic установщик не изменяет.

```bash
git -C "$PROJECT" add -- .prifly/project.yaml .prifly/workflows/classic-go-tests
git -C "$PROJECT" diff --cached --stat
git -C "$PROJECT" commit -m "Add optional Classic Go tests"
```

## 2. Подготовить машину без облачных вызовов

Пример оставляет список провайдеров пустым. Для обоих маршрутов нужен утверждённый публичный снимок Core.
Путь к нему задайте до запуска. Файлы снимка подготовьте до первого допуска `tests`.

```bash
"$BIN" project local set --repository "$PROJECT" \
  --allow-executable "python=$(realpath "$(command -v python3)")" \
  --env "PILOT_SOURCE_SNAPSHOT=$PRIVATE/snapshot"
```

Добавьте в `.prifly/local.yaml` одно поле `test_offload_profile: /absolute/path/to/private-pilot/profile.json`.
Подставьте фактический путь `$PRIVATE/profile.json`. Этот путь должен оставаться свободным до подтверждения снимка.
Если хост вызовет `drive` раньше, Core вернёт `test_offload_profile_unavailable` до создания попытки.
Не используйте пустой профиль по этому пути. При первом локальном допуске Core закрепит отсутствие снимка.

Создайте отдельный шаблон для локального запуска.

```bash
(umask 077; set -C; echo '{"providers":[]}' > "$PRIVATE/profile-template.json")
```

Для разрешённого провайдера укажите настройки в `profile-template.json` до подтверждения снимка.
Машинный профиль с провайдером настраивается [по контракту Core](https://github.com/StenHigh/prifly/blob/86e54bfac963aa64be2a0eb851b8c4b88a001a43/examples/operations/operations.md#L55-L169).
Допустим только разрешённый CPU-профиль с `no_paid_overage: true`. Платный перерасход запрещён.
CLI, аккаунт, порядок провайдеров, резерв, лимиты и журнал `profile.json.jobs` остаются на машине.
Оставьте время на сверку и остановку в пределах 3600 секунд шага. Для проверки без аккаунта используйте [поддельный провайдер](acceptance.md).

## 3. Проверить и запустить

`task.json` — пример задания для Core. Уточните задачу и локальную команду `gate_checks` до подготовки.
При необходимости добавьте обязательный для проекта `--naming-input` в массив `args`.

```bash
pilot_prifly() { "$BIN" --project "$AUTHORITY" "$@"; }
pilot_prifly project compile --repository "$PROJECT" --package classic-go-tests \
  --package-profile fast --host codex-cli --output "$PRIVATE/compiled"
args=(--repository "$PROJECT" --launch classic-go-tests --host codex-cli
      --workspace worktree --package-profile fast --decision-policy attended
      --input "task=$SOURCE/examples/classic-go-tests/task.json" --allow-execution
      --preflight-answer plan_tests=true --preflight-answer 'gate_warnings="ignore"'
      --preflight-answer 'gate_checks="go test ./internal/flow"'
      --preflight-answer 'plan_constraints=""' --preflight-answer 'roadmap_linkage="skip"')
pilot_prifly project questionnaire --prepare "${args[@]}" --json > "$PRIVATE/prepare.json"
cat "$PRIVATE/prepare.json"
```

Проверьте список программ, разрешение внешних эффектов и включение `tests`. После проверки используйте точный `review_digest`.

```bash
pilot_prifly project start "${args[@]}" --expected-launch-digest "$(jq -r .review_digest "$PRIVATE/prepare.json")" \
  --json > "$PRIVATE/start.json"
RUN=$(jq -r .run_id "$PRIVATE/start.json")
pilot_prifly run status "$RUN" --json
```

Core возвращает `project-start/12` с `core-read/47`. Хост отвечает за шаги с агентом.

## 4. Подтвердить снимок и прочитать отчёт

После `implement` остановите хост перед следующим `run drive`. Возьмите полный `head_commit` из принятого артефакта `implementation`.
Допускайте только уже опубликованный и разрешённый коммит Core. Для неопубликованной разработки используйте обычный Classic.
Скрипт Core берёт архив из публичного репозитория. Рабочее дерево и файлы проекта передавать нельзя.

```bash
HEAD_COMMIT=REPLACE_WITH_APPROVED_PUBLIC_IMPLEMENTATION_SHA
python3 -B "$CORE/scripts/prifly_colab_snapshot.py" "$HEAD_COMMIT" go-test "$PRIVATE/snapshot"
cat "$PRIVATE/snapshot/source.json"
```

Сверьте SHA, SHA-256 архива и набор тестов с разрешением владельца. Для подтверждённого снимка выполните следующие команды.

```bash
(
  set -eu
  umask 077
  pending=$(mktemp "$PRIVATE/profile.XXXXXX")
  trap 'rm -f "$pending"' EXIT
  jq -e --arg revision "$HEAD_COMMIT" --slurpfile pin "$PRIVATE/snapshot/source.json" '
    select(($pin | length) == 1 and $pin[0].revision == $revision and $pin[0].suite == "go-test")
    | .snapshot = $pin[0]
  ' "$PRIVATE/profile-template.json" > "$pending"
  ln "$pending" "$PRIVATE/profile.json"
)
```

Команда сохраняет список провайдеров, бюджеты и пороги нагрузки. Она откажется заменить существующий профиль.
Если команда завершилась ошибкой, остановитесь до выяснения причины. Для нового снимка используйте новый каталог до запуска Run.
Core закрепляет снимок при первом допуске.
[Проверка SHA](classic-go-tests/project/files/check_revision.py) отклоняет несовпадение с `implementation.head_commit` до `execute`.
Старый отчёт о другом SHA не подтверждает текущую реализацию.

Продолжите тот же Run.

```bash
pilot_prifly run drive "$RUN"
pilot_prifly run status "$RUN" --json > "$PRIVATE/status.json"
jq '.run.attempts[] | select(.test_placement) |
    {id, test_placement, verdict: .accepted.verdict, report: (.accepted.outputs.report // .recovered_test_report)}' \
  "$PRIVATE/status.json"
```

Выберите ID проверяемой попытки. Core сверяет вердикт с `outcome` в отчёте. Поле `summary` служит описанием.

```bash
ATTEMPT=REPLACE_WITH_ATTEMPT_ID
jq -e --arg id "$ATTEMPT" '.run.attempts[$id] | .accepted.outputs.report // .recovered_test_report' \
  "$PRIVATE/status.json" > "$PRIVATE/ref.json"
pilot_prifly artifact export --ref "$PRIVATE/ref.json" --output "$PRIVATE/report.json"
jq .outcome "$PRIVATE/report.json"
```

## 5. Восстановить выполнение

1. При `test_execution_unavailable` проверьте причину. После освобождения ресурса или подтверждённого отказа провайдера повторите `pilot_prifly run drive "$RUN"`.
2. При `input_rejected` сравните `test_placement.snapshot` с принятым `head_commit`. Для правильной ревизии восстановите исходный архив и манифест с тем же SHA-256.
3. Если Core закрепил другой SHA или пустой снимок, остановите повторы. Изменение профиля уже не изменит допуск этой активации.
   Другой снимок требует отдельного решения владельца после проверки состояния Run. Не обходите ожидание новым запуском.
4. При потере ответа исполнитель один раз вызывает `recover` у выбранного провайдера. Сохраните журнал, профиль и Core с `core-state/47`.
5. При `uncertain` не запускайте новое задание. Дождитесь подтверждения остановки, принадлежности сеанса и учёта расхода.
6. Для ручной сверки используйте только подтверждённый отчёт этой попытки. Команда завершает Run как `failed` и сохраняет `recovered_test_report`.

```bash
PROOF=/absolute/path/to/confirmed-settlement.json
pilot_prifly run resolve "$RUN" --attempt "$ATTEMPT" --outcome applied \
  --reason "Owner confirmed stop and accounting for this job" --test-report "$PROOF"
```

### Продолжение после остановки на `verify`

Если `tests` уже прошёл, а `verify` завершил Run с `rejected`, подготовьте продолжение. Оно создаёт дочерний Run.
Проверьте `recovery.frontier_stage_id == "verify"` и присутствие `tests` в `recovery.reused`.
Если план предлагает запустить `tests` снова, остановитесь. Такой запуск потребует отдельного допуска.

```bash
resume_args=(--repository "$PROJECT" --launch classic-go-tests --source-run "$RUN"
             --host codex-cli --allow-execution)
pilot_prifly project continue "${resume_args[@]}" --prepare --json > "$PRIVATE/continue.json"
cat "$PRIVATE/continue.json"
jq -e '.recovery | .frontier_stage_id == "verify" and any(.reused[]; .stage_id == "tests")' \
  "$PRIVATE/continue.json" &&
  pilot_prifly project continue "${resume_args[@]}" --expected-launch-digest "$(jq -r .review_digest "$PRIVATE/continue.json")"
```
