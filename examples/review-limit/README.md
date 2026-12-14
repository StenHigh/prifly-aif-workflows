# Одно ревью исправленного коммита

Classic 3.8.1 получает решение владельца в исходном Run. Минимальная версия Pri-Fly — 0.13.103. Для выпуска v1.63.0 используйте стабильный Pri-Fly 0.13.116. [Приёмка ревью в v1.62.0](../../docs/releases/v1.62.0.md).
Обычная ветвь открывает вопрос после последнего принятого исправления, когда изменился SHA.
Вопрос закрепляет полный SHA и ссылку на последний отчёт. Команда `review_limit.py` дополнительно показывает сводку и сравнение замечаний.

```text
отчёт по A → принятый fix B → вопрос в том же Run
                                ├─ остановить → partial («Остановил владелец»)
                                └─ проверить B → одно ревью
                                                  ├─ чисто → commit → done
                                                  └─ препятствие → fix C → вопрос о C
```

## Запустить обычный Classic с одним раундом

Укажите `SOURCE` как корень checkout с Classic 3.8.1, `BIN` как путь к бинарнику Pri-Fly.
Укажите `PROJECT` как корень нового Git-проекта с исходным коммитом, `AUTHORITY` как его каталог состояния.
`AIF_SKILLS` содержит каталоги установленных навыков AI Factory 2.19.0 для Codex CLI.
Выполните в Bash. Шаблон расширения предназначен для нового проекта.

```bash
"$BIN" project init --repository "$PROJECT" --state-root "$AUTHORITY" --host codex-cli
mkdir -p "$PROJECT/.prifly/workflows" "$PROJECT/.codex/skills"
cp -R "$SOURCE/aif-classic" "$SOURCE/examples/review-limit/review-commit" "$PROJECT/.prifly/workflows/"
cp "$SOURCE/examples/review-limit/project.yaml" "$PROJECT/.prifly/project.yaml"
cp "$SOURCE/examples/review-limit/ordinary-extend.yaml" "$PROJECT/.prifly/workflows/aif-classic/extend.yaml"
for skill in aif-warmup aif-plan aif-improve aif-implement aif-verify aif-security-checklist aif-review aif-fix aif-commit; do
  cp -R "$AIF_SKILLS/$skill" "$PROJECT/.codex/skills/"
done
python3 "$SOURCE/tools/install_composition_contracts.py" --binary "$BIN" --project "$AUTHORITY"
git -C "$PROJECT" add .prifly .codex
git -C "$PROJECT" commit -m 'Install Classic with one review round'
pf() { "$BIN" --json --project "$AUTHORITY" "$@"; }
WORK=$(mktemp -d)
pf project compile --repository "$PROJECT" --host codex-cli --package aif-classic --output "$WORK/compiled"
options=(--repository "$PROJECT" --host codex-cli --launch aif-classic --workspace worktree
         --input "task=$SOURCE/examples/classic/task.json" --decision-policy attended --package-profile fast
         --preflight-answer 'plan_tests=true' --preflight-answer 'plan_constraints=""'
         --preflight-answer 'roadmap_linkage="skip"' --preflight-answer 'gate_checks=""'
         --preflight-answer 'gate_warnings="ignore"')
pf project questionnaire "${options[@]}" --prepare > "$WORK/preview.json"
jq '{execution, workflow, review_digest}' "$WORK/preview.json"
RID=$(pf project start "${options[@]}" --expected-launch-digest "$(jq -er .review_digest "$WORK/preview.json")" | jq -er .run_id)
pf run drive "$RID"
pf session task --run "$RID" --all
```

После принятого исправления Core открывает решение `review_repaired_commit` на стадии `owner-reviews`.
В Full откройте ожидающий вопрос исходного Run. Вопрос показывает SHA исправления и идентификатор последнего отчёта.
Перед ответом хост может показать номер раунда, последнее исправление, повторные и новые замечания.

```bash
python3 "$SOURCE/tools/review_limit.py" --binary "$BIN" --project "$AUTHORITY" --run "$RID" --text
```

Ответьте через Full или через хост. После перезапуска используйте тот же Run и ожидающий запрос.
Для ответа через CLI задайте `ANSWER=true` для одного ревью или `ANSWER=false` для остановки.
Прочитайте сохранённую версию и идентификатор запроса.

```bash
pf run decisions "$RID" > "$WORK/pending.json"
jq '{pending, pending_request_digest, run_version}' "$WORK/pending.json"
pf run decision "$RID" answer --decision review_repaired_commit --value "$ANSWER" \
  --request-digest "$(jq -er .pending_request_digest "$WORK/pending.json")" \
  --expected-run-version "$(jq -er .run_version "$WORK/pending.json")"
pf run drive "$RID"
pf session task --run "$RID" --all
```

Хост завершает запрос после доставки ответа. При остановке Run возвращает последний `gate` и отдельный результат `stop_reason` со значением «Остановил владелец».
Повторная доставка с прежними реквизитами сохраняет первое решение. Для следующего отчёта требуется свой ответ.
После каждого исправимого замечания шаг `fix` получает проверенный результат и отчёт. Следующий вопрос показывает SHA принятого исправления.
Количество согласий владельца не ограничено. После каждого принятого исправления владелец снова выбирает одно ревью или остановку.
Даже при заданном `--runtime-answer` Core ждёт ответа владельца на вопрос о конкретном SHA.

Ожидающий Run продолжает работу после ответа. Для нового запуска из завершённого `partial` обычного Classic доступны команды:

```bash
resume=(--repository "$PROJECT" --launch aif-classic --host codex-cli --source-run "$RID")
pf project continue "${resume[@]}" --prepare > "$WORK/continue.json"
jq '{workflow, review_digest}' "$WORK/continue.json"
pf project continue "${resume[@]}" --expected-launch-digest "$(jq -er .review_digest "$WORK/continue.json")"
```

История завершённых Run хранит граф и решения своего запуска. [Задача пакетов №24](https://github.com/StenHigh/prifly-aif-workflows/issues/24) · [Контракт решения Core №31](https://github.com/StenHigh/prifly/issues/31)

## Прочитать данные вопроса из существующего Run

Задайте `SOURCE` как корень этого checkout, `BIN` как путь к сборке Pri-Fly с `owner_attempt` и `AUTHORITY` как каталог состояния исходного проекта.
Переменная `SOURCE_RUN` содержит полный идентификатор Run, который исчерпал обычный лимит ревью.

```bash
EVIDENCE_DIR=$(mktemp -d)
python3 "$SOURCE/tools/review_limit.py" --binary "$BIN" --project "$AUTHORITY" --run "$SOURCE_RUN" > "$EVIDENCE_DIR/question.json"
jq -e '{question, last_fix: .last_fix.summary, reviewed_commit, previous_findings: .previous_review.gate.findings, comparison}' "$EVIDENCE_DIR/question.json"
jq -e '.implementation' "$EVIDENCE_DIR/question.json" > "$EVIDENCE_DIR/implementation.json"
jq -e '.previous_review.gate' "$EVIDENCE_DIR/question.json" > "$EVIDENCE_DIR/previous-gate.json"
```

JSON содержит номер раунда и лимит, SHA из входа прежнего ревью, исправленный SHA, сводку принятого `fix` и отчёт ревьюера.
Ссылки на артефакты и идентификаторы попыток указывают на конкретное исполнение. Чтение завершённого Run даёт историческую запись.
Поле `comparison` сравнивает тексты замечаний со всеми предшествующими раундами этой серии. Изменённую формулировку оно считает новым текстом.
При первом раунде или неполной истории оно сообщает «Сравнение недоступно». При иной причине остановки команда завершится с диагностикой.

## Самостоятельный запуск в учебном проекте

Откройте Bash в корне этого checkout. Задайте `BIN` абсолютным путём к сборке Pri-Fly с `owner_attempt`.
Задайте `AIF_SKILLS` каталогом установленных навыков AI Factory для выбранного хоста. Пример использует `codex-cli`, Git, Python 3 и jq.
Команды создают новый Git-проект, каталог состояния и три настоящих коммита.

```bash
set -euo pipefail
SOURCE=$(pwd -P)
: "${BIN:?Set BIN to the prifly executable with owner_attempt}"
: "${AIF_SKILLS:?Set AIF_SKILLS to the directory containing the installed aif-* skills}"
WORK=$(mktemp -d)
PROJECT="$WORK/project"
AUTHORITY="$WORK/authority"
git init -q -b main "$PROJECT"
git -C "$PROJECT" config user.name 'Review example'
git -C "$PROJECT" config user.email 'review@example.invalid'
git -C "$PROJECT" config commit.gpgsign false
"$BIN" project init --repository "$PROJECT" --state-root "$AUTHORITY" --host codex-cli
cp "$SOURCE/examples/review-limit/project.yaml" "$PROJECT/.prifly/project.yaml"
mkdir -p "$PROJECT/.prifly/workflows" "$PROJECT/.codex/skills"
cp -R "$SOURCE/aif-classic" "$SOURCE/examples/review-limit/review-commit" "$PROJECT/.prifly/workflows/"
for skill in aif-warmup aif-plan aif-improve aif-implement aif-verify aif-security-checklist aif-review aif-fix aif-commit; do
  cp -R "$AIF_SKILLS/$skill" "$PROJECT/.codex/skills/"
done
python3 "$SOURCE/tools/install_composition_contracts.py" --binary "$BIN" --project "$AUTHORITY"
pf() { "$BIN" --json --project "$AUTHORITY" "$@"; }
pf project local set --repository "$PROJECT" --allow-executable "python=$(python3 -c 'import os, sys; print(os.path.realpath(sys.executable))')"
printf 'hello' > "$PROJECT/greeting.txt"
git -C "$PROJECT" add .
git -C "$PROJECT" commit -qm 'Greeting with a missing newline'
BASE=$(git -C "$PROJECT" rev-parse HEAD)
printf 'hello\n' > "$PROJECT/greeting.txt"
git -C "$PROJECT" commit -qam 'Restore the newline'
FIXED=$(git -C "$PROJECT" rev-parse HEAD)
printf 'later revision\n' > "$PROJECT/greeting.txt"
git -C "$PROJECT" commit -qam 'Later unrelated revision'
jq -n --arg base "$BASE" --arg head "$FIXED" '{base_commit:$base, head_commit:$head, changed_files:["greeting.txt"]}' > "$WORK/implementation.json"
cp "$SOURCE/examples/review-limit/previous-gate.json" "$WORK/previous-gate.json"
```

Проверьте сборку и сводку. Выбранный Python исполняет поставляемый программный шаг, который читает объекты Git.
Для реального исправления используйте пару JSON из предыдущего раздела и проект, в котором доступны оба коммита.

```bash
pf project compile --repository "$PROJECT" --host codex-cli --package review-commit --output "$WORK/compiled"
options=(--repository "$PROJECT" --host codex-cli --launch review-commit --workspace worktree --allow-execution
         --input "implementation=$WORK/implementation.json" --input "previous_gate=$WORK/previous-gate.json")
pf project questionnaire "${options[@]}" --prepare > "$WORK/preview.json"
jq '{workflow, execution, input_digests, review_digest}' "$WORK/preview.json"
```

После проверки сводки запустите один Run. Передайте выданное задание хосту `codex-cli`.

```bash
RID=$(pf project start "${options[@]}" --expected-launch-digest "$(jq -er .review_digest "$WORK/preview.json")" | jq -er .run_id)
pf run drive "$RID"
pf session task --run "$RID" --all
```

При чистом ревью Run возвращает `succeeded`. При замечании или недоступной проверке Run возвращает `partial` со свежим `gate`.
Если Git не находит коммит или ревьюер указывает другой SHA, Run возвращает `rejected`.
Ручной запуск выполняет только захват коммита и ревью. Для повторной проверки создайте новый Run.
Штатный `project continue` относится к обычному Classic. [Команды продолжения Classic](../classic/README.md)

## Подключить к собственному workflow

В `extend.yaml` вызывающего пакета объявите `imports: {classic: aif-classic}`.
В стадии `call` вызовите `classic.review-commit` с входами `implementation` и `previous_gate`.
Они используют общие схемы `aif:schema/implementation@1.2.0` и `aif:schema/gate-result@1.3.0`.
Родитель получает неизменённый вход `implementation` и свежий `gate` для исходов `succeeded` и `partial`.
Готовый вызывающий пакет показывает все переходы. [extend.yaml](review-commit/extend.yaml) · [workflow.yaml](review-commit/workflow.yaml)

Захват сохраняет идентификаторы обоих коммитов и деревьев Git. Git строит патч по этим деревьям с атрибутами исправленного коммита.
Для патча вне предела артефакта Core или в другой кодировке ревьюер читает объекты по идентификаторам деревьев.
