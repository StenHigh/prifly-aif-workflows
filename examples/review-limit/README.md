# Одно ревью исправленного коммита

Classic и Profiled 3.5.0 из рабочего дерева предоставляют публичный workflow `review-commit`. Пример проверен на Pri-Fly 0.13.99.
В обычном Classic последнее принятое исправление при исчерпании лимита завершает Run с `partial`.
До выпуска поддержки Core №31 дополнительное ревью запускает владелец явной командой. [Issue №24](https://github.com/StenHigh/prifly-aif-workflows/issues/24) · [Core №31](https://github.com/StenHigh/prifly/issues/31)

```text
История Classic → отчёт к A + принятый fix B → данные вопроса
Отдельный запуск → объекты Git для B → одно ревью → свежий отчёт
```

## Прочитать данные вопроса из существующего Run

Задайте `SOURCE` как корень этого checkout, `BIN` как путь к выпущенному Pri-Fly и `AUTHORITY` как каталог состояния исходного проекта.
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

Откройте Bash в корне этого checkout. Задайте `BIN` абсолютным путём к Pri-Fly 0.13.99.
Задайте `AIF_SKILLS` каталогом установленных навыков AI Factory для выбранного хоста. Пример использует `codex-cli`, Git, Python 3 и jq.
Команды создают новый Git-проект, каталог состояния и три настоящих коммита.

```bash
set -euo pipefail
SOURCE=$(pwd -P)
: "${BIN:?Set BIN to the released prifly executable}"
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
Для Profiled установите его папку, объявите пакет в проекте и укажите `imports: {classic: aif-profiled}`.
В стадии `call` вызовите `classic.review-commit` с входами `implementation` и `previous_gate`.
Они используют общие схемы `aif:schema/implementation@1.2.0` и `aif:schema/gate-result@1.3.0`.
Родитель получает неизменённый вход `implementation` и свежий `gate` для исходов `succeeded` и `partial`.
Готовый вызывающий пакет показывает все переходы. [extend.yaml](review-commit/extend.yaml) · [workflow.yaml](review-commit/workflow.yaml)

Захват сохраняет идентификаторы обоих коммитов и деревьев Git. Git строит патч по этим деревьям с атрибутами исправленного коммита.
Для патча вне предела артефакта Core или в другой кодировке ревьюер читает объекты по идентификаторам деревьев.
