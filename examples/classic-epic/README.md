# Эпик Classic с Codex и GitLab

Для текущего примера используйте Classic 3.6.0 и Pri-Fly 0.13.101.
Опубликованный пилот использовал Classic 3.4.0, Pri-Fly 0.13.98 и Codex CLI 0.167.1. [Пилот v1.60.0](https://github.com/StenHigh/prifly-aif-workflows/tree/v1.60.0/examples/classic-epic).
Создайте отдельный проект GitLab и дайте оператору право сливать MR в ветку эпика.
Скопируйте `.gitlab-ci.yml` и `check.sh` из [заготовки](gitlab-fixture) в checkout.
Закоммитьте их в ветку эпика и отправьте ветку в GitLab.
Выберите метод слияния Merge commit и включите требование успешного pipeline.
Job `acceptance` проверяет принятые файлы.

```text
B ── review → CI → merge → подтверждение ──┐
                                        ├── D получает точный SHA ветки эпика
C ── review → CI → merge → подтверждение ──┘
     └─ три раунда → решение в чате → следующая серия
```

## Подготовить отдельные запуски

Укажите абсолютные пути. `PROJECT` — локальный checkout тестового проекта GitLab.
`AUTHORITY` — новый каталог состояния Pri-Fly. `CORE_SOURCE` — checkout Core,
содержащий адаптер `examples/epic-hosts/codex-app-server.py` из
[ревизии 8d60adaa](https://github.com/StenHigh/prifly/tree/8d60adaa64bece27c5286e089f58aee903eeb665/examples/epic-hosts).
Установите навыки AI Factory для Codex App в `$PROJECT/.agents/skills`.
Подготовьте GitLab CLI и доступ Git к этому проекту. Профиль ниже предназначен для нового проекта.

```bash
BIN=/absolute/path/to/prifly-v0.13.101
SOURCE=/absolute/path/to/aif-workflows-checkout
CORE_SOURCE=/absolute/path/to/prifly-source
PROJECT=/absolute/path/to/test-gitlab-checkout
PILOT=/absolute/path/to/private-pilot-state
AUTHORITY="$PILOT/authority"
EXAMPLE="$SOURCE/examples/classic-epic"
TARGET=epic

git -C "$PROJECT" switch -c "$TARGET"
cp "$EXAMPLE/gitlab-fixture/.gitlab-ci.yml" "$EXAMPLE/gitlab-fixture/check.sh" "$PROJECT/"
git -C "$PROJECT" add .gitlab-ci.yml check.sh
git -C "$PROJECT" commit -m "Set up epic acceptance"
git -C "$PROJECT" push -u origin "$TARGET"

mkdir -m 700 -p "$PILOT" "$PILOT/codex-host"
"$BIN" version
"$BIN" capabilities
"$BIN" project init --repository "$PROJECT" --state-root "$AUTHORITY" --host codex-app
cp "$EXAMPLE/project.yaml" "$PROJECT/.prifly/project.yaml"
mkdir -p "$PROJECT/.prifly/workflows"
cp -R "$SOURCE/aif-classic" "$PROJECT/.prifly/workflows/aif-classic"
cp -R "$EXAMPLE/epic-classic" "$PROJECT/.prifly/workflows/epic-classic"
cp -R "$EXAMPLE/coordinator" "$PROJECT/.prifly/workflows/epic-coordinator"
cp -R "$PROJECT/.prifly/workflows/aif-classic/decisions" \
  "$PROJECT/.prifly/workflows/epic-classic/decisions"
python3 "$SOURCE/tools/install_composition_contracts.py" --binary "$BIN" --project "$AUTHORITY"

pf() { "$BIN" --project "$AUTHORITY" --json "$@"; }
pf capacity set --capacity 4 --reason "Pilot with two active tasks"
pf project compile --repository "$PROJECT" --host codex-app --package epic-classic --output "$PILOT/compiled"
```

Обычная команда `project start --launch aif-classic` использует [пример Classic](../classic/README.md).
В запуске `epic-classic` проектный `extend.yaml` включает серии ревью и привязывает ресурс
`heavy` к `implement`. Core допускает одну попытку с этим ресурсом на всю authority.
При освобождении ресурса `project epic host --watch` продолжает исходный Run.

## Утвердить граф и запустить B и C

```bash
printf '%s\n' '{"status":"pending"}' > "$PILOT/ticket.json"
EPIC=$(pf project start --repository "$PROJECT" --launch epic-coordinator \
  --host codex-app --input "ticket=$PILOT/ticket.json" | jq -er .run_id)
python3 "$EXAMPLE/plan.py" "$EPIC" "$PILOT/compiled" operator > "$PILOT/plan.json"
cat "$PILOT/plan.json"
# После утверждения графа.
pf project epic open --repository "$PROJECT" --file "$PILOT/plan.json" --command-id classic-epic:open
```

В отдельном терминале запустите `codex app-server --listen "unix://$PILOT/codex.sock"`.
Сокет и журнал принадлежат оператору, указанному в графе. [Протокол Codex App Server](https://learn.chatgpt.com/docs/app-server#protocol).

```bash
export PRIFLY_EPIC_CODEX_SOCKET="$PILOT/codex.sock"
export PRIFLY_EPIC_CODEX_STATE="$PILOT/codex-host"
export PRIFLY_EPIC_CODEX_PARTICIPANT=operator
install -m 700 "$CORE_SOURCE/examples/epic-hosts/codex-app-server.py" "$PILOT/epic-codex"
pf project epic host --repository "$PROJECT" --run "$EPIC" --watch \
  --adapter "$PILOT/epic-codex" --allow-execution > "$PILOT/host.log" &
```

Для B и C используйте один SHA целевой ветки. `TARGET` — имя ветки эпика в GitLab.
Дождитесь ID в `.state.chat.id` каждой задачи в выводе `project epic show`.
Исполняйте handoff Classic через подготовленный assisted host в соответствующем чате.

```bash
git -C "$PROJECT" fetch --no-tags origin "refs/heads/$TARGET"
BASE=$(git -C "$PROJECT" rev-parse FETCH_HEAD)
launch_task() {
  local task="$1" base="$2" chat digest
  chat=$(pf project epic show --repository "$PROJECT" --run "$EPIC" |
    jq -er --arg task "$task" '.tasks[] | select(.definition.id == $task) | .state.chat.id')
  local -a args=(--repository "$PROJECT" --launch epic-classic --host codex-app
    --epic-run "$EPIC" --epic-task "$task" --epic-chat "$chat"
    --workspace worktree --workspace-commit "$base" --package-profile fast
    --decision-policy attended --preflight-answer plan_tests=true
    --preflight-answer 'gate_checks="sh check.sh"' --preflight-answer 'gate_warnings="ignore"'
    --preflight-answer 'plan_constraints=""' --preflight-answer 'roadmap_linkage="skip"'
    --runtime-answer 'improve_apply="none"')
  pf project questionnaire --prepare "${args[@]}" | tee "$PILOT/prepare-$task.json" >&2
  digest=$(jq -er .review_digest "$PILOT/prepare-$task.json")
  pf project start "${args[@]}" --expected-launch-digest "$digest" --command-id "classic-epic:start:$task"
}
launch_task B "$BASE"
launch_task C "$BASE"
```

После трёх раундов с замечаниями шаг `continue-review` запрашивает решение через Decision Bridge.
Оставьте `continue_epic_review` без предварительного ответа при запуске.
В чате задачи отправьте `/prifly-answer REQUEST_DIGEST "yes"` или замените значение на `"no"`.
Подставьте digest из текущего уведомления. `yes` разрешает ещё три раунда в том же Run.
Для каждой следующей серии нужен новый ответ. Граф допускает до восьми серий в одном Run.
Предел учитывает бюджеты Core на шаги и переходы. `no` завершает Run с итогом `partial` и последним gate.
Зависимая задача остаётся заблокированной.

Чтобы возобновить ожидание, перезапустите команду `project epic host --watch` с тем же
Run ID, сокетом и каталогом журнала. Настройте сохранение истории App Server.
Core продолжит готовый Run по сохранённому состоянию. Отдельный `project continue`
создаёт продолжение завершённого Run и не нужен для этого ожидания.

## Слить MR и запустить D

Создайте MR для B и C из веток, содержащих точные SHA их итоговых артефактов.
Подставьте ID проекта GitLab и имена новых исходных веток.

```bash
GITLAB_PROJECT=12345
SOURCE_B=task-b
SOURCE_C=task-c
publish_mr() {
  local task="$1" source="$2" run head
  run=$(pf project epic show --repository "$PROJECT" --run "$EPIC" |
    jq -er --arg task "$task" '.tasks[] | select(.definition.id == $task) | .state.run_id')
  pf run status "$run" | jq -e '.run | select(.outcome == "succeeded") | .output_artifacts.implementation' \
    > "$PILOT/result-$task.json"
  pf artifact export --ref "$PILOT/result-$task.json" --output "$PILOT/implementation-$task.json" >&2
  head=$(jq -er .head_commit "$PILOT/implementation-$task.json")
  git -C "$PROJECT" push origin "$head:refs/heads/$source" >&2
  glab api --hostname gitlab.com --method POST "projects/$GITLAB_PROJECT/merge_requests" \
    -f "source_branch=$source" -f "target_branch=$TARGET" -f "title=Epic task $task" | jq -er .iid
}
MR_B=$(publish_mr B "$SOURCE_B")
MR_C=$(publish_mr C "$SOURCE_C")
```

Дождитесь успешных pipeline. Запускайте интеграцию целевой ветки через один общий каталог журнала.
Скрипт сверяет принятое ревью Classic и обязательные jobs на этом SHA.
Он сериализует слияния и подтверждает их в Core после проверки истории Git.

```bash
integration() {
  python3 "$EXAMPLE/gitlab_merge.py" --binary "$BIN" --authority "$AUTHORITY" \
    --repository "$PROJECT" --gitlab-project "$GITLAB_PROJECT" --target "$TARGET" \
    --epic "$EPIC" --journal "$PILOT/merge" "$@"
}
integration merge B "$MR_B" "$SOURCE_B" --required-job acceptance
integration merge C "$MR_C" "$SOURCE_C" --required-job acceptance
PIN=$(integration dependent-commit D)
launch_task D "$PIN" | tee "$PILOT/start-D.json"
D_WORKTREE=$(jq -er .workspace_path "$PILOT/start-D.json")
test "$(git -C "$D_WORKTREE" rev-parse HEAD)" = "$PIN"
test -f "$D_WORKTREE/B.txt" && test -f "$D_WORKTREE/C.txt"
(cd "$D_WORKTREE" && sh check.sh)
```

После потери ответа повторите команду с теми же аргументами и журналом.
Если GitLab уже подтверждает слияние, скрипт завершит запись в Pri-Fly.
Если запрос не завершился и GitLab показывает открытый MR, проверьте его
состояние и повторите ту же операцию с `--retry-pending`.

```bash
integration merge B "$MR_B" "$SOURCE_B" --required-job acceptance --retry-pending
```

Перед повтором скрипт проверяет записанный gate, точный SHA, состояние MR и
обязательные jobs. Операции с другим MR ждут сверки этого слияния.
[GitLab проверяет исходный SHA при слиянии](https://docs.gitlab.com/api/merge_requests/#merge-a-merge-request).
Путь рабочей копии D берётся из `workspace_path` ответа reviewed start.

## Повторить проверку Core

```sh
python3 -B tests/probes/classic_epic.py --binary "$BIN"
python3 -B tests/probes/classic_epic.py --binary "$BIN" --decline
```

Проба использует настоящий Core, Git и сценарные ответы. Она проверяет независимые запросы
после третьего и шестого раунда, отказ на второй запрос и ожидание `heavy` в исходном Run.
Результаты живой приёмки фиксируются в [записи выпуска](../../docs/changes/classic-epic/release-guide.md).
