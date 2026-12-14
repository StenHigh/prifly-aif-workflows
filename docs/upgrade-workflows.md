# Перейти на новые версии workflow

Эта инструкция переводит существующий проект на [выпуск v1.63.0](releases/v1.63.0.md). Проверенная версия Pri-Fly — **0.13.116**. Для обычного обновления Pri-Fly сохраняет проектный `extend.yaml` и каталог `project/`. Вы переносите настройки в актуальный формат и создаёте новый Run.

В v1.63.0 версии семи пакетов и общих схем совпадают с v1.62.0. Для уже установленного v1.62.0 обновление пакетов не требуется.
[Пилот Go-тестов](../examples/classic-go-tests/README.md) устанавливают отдельно на совместимом Core.

```text
Выбрать выпуск → Выбрать каталог состояния → Обновить пакеты
                                                     ↓
                             Проверить новый Run ← Перенести настройки
```

## 1. Подготовить проект и выпуск

Завершите работу активных Run в текущем проекте. Сохраните изменения проекта в Git. Сохраните отдельно локальные настройки из `.prifly/local.yaml` и критерии из `PROJECT.md` вашего runner. Для клона зафиксируйте в Git действующий профиль и проектные расширения. Посмотрите `packages` и `launches` в `.prifly/project.yaml`. Запишите имена установленных пакетов, их `origin` и имена нужных запусков.

Подставьте абсолютные пути. `AUTHORITY` — каталог состояния из `authority_root` в `.prifly/local.yaml`. `SOURCE` — отдельный checkout этого репозитория. `TARGET_REF` выбирает выпуск `v1.63.0`.

```bash
BIN=/absolute/path/to/prifly
PROJECT=/absolute/path/to/project
AUTHORITY=/absolute/path/to/project-authority
SOURCE=/absolute/path/to/aif-workflows
SCRATCH=/absolute/path/to/new-scratch
TARGET_REF=v1.63.0
HOST=codex-cli

"$BIN" version --json
"$BIN" --project "$AUTHORITY" run list
"$BIN" --project "$AUTHORITY" claim list
"$BIN" --project "$AUTHORITY" package list
git -C "$PROJECT" status --short

git clone https://github.com/StenHigh/prifly-aif-workflows.git "$SOURCE"
TARGET_COMMIT=$(git -C "$SOURCE" rev-parse --verify "$TARGET_REF^{commit}")
git -C "$SOURCE" switch --detach "$TARGET_COMMIT"
mkdir -p "$SCRATCH"
```

Настройки машины могут содержать пути к разрешённым командам. Используйте их при переносе в новый checkout. Для проекта с `codex-app` или `claude-code` задайте свой `HOST` и подготовьте skills для этого хоста.

## 2. Выбрать каталог состояния

Если в списке пакетов есть `aif:package/composition-contracts` версии 1.x, используйте новый каталог состояния. При импорте 2.0.0 поверх 1.x Pri-Fly возвращает `component_identity_conflict`. Новый пакет содержит схемы, которыми уже владеет прежний пакет.

Для профиля `/3`, `/4` или `/5` с сохранённым `origin` используйте новый Git-клон. Pri-Fly создаст локальные настройки и каталог состояния. Клон сохранит отслеживаемые `project.yaml`, workflow и проектные расширения.

```bash
NEW_PROJECT=/absolute/path/to/new-project-checkout
NEW_AUTHORITY=/absolute/path/to/new-project-authority

git clone --no-local "$PROJECT" "$NEW_PROJECT"
git -C "$NEW_PROJECT" switch -c prifly-modern
"$BIN" project init --repository "$NEW_PROJECT" --state-root "$NEW_AUTHORITY"
PROJECT="$NEW_PROJECT"
AUTHORITY="$NEW_AUTHORITY"
```

Укажите новый путь вне Git-клона для `NEW_AUTHORITY`. Верните локальные настройки через `project local set`. Если Pri-Fly сообщает об отсутствующем runner, добавьте его через `project runners add --host "$HOST" --repository "$PROJECT"`. Затем обновите пакеты в новом клоне.

При отсутствии конкурирующего пакета схем можно обновить текущий проект с его каталогом состояния. Для старого профиля или ручной установки перейдите к разделу чистой установки.

## 3. Обновить установленные пакеты

Для профиля проекта `prifly-project-profile/3`, `/4` или `/5` с сохранённым `origin` примените `update`. Если вы подключали W6, сначала снимите его вставки и файлы по сохранённому плану установки в обновляемом checkout. Порядок описан в [инструкции W6](../examples/review-uiux-extensions/README.md#обновление-и-удаление).

Если проект использует `aif-profiled`, сохраните установленную папку и исходный launch для его Run. Для новых задач установите `aif-classic` отдельно. Полный порядок и архивный тег указаны в [руководстве выпуска](releases/v1.61.0.md#переход-с-aif-profiled).

В `PACKAGES` укажите только установленные пакеты из этого репозитория. Используйте ключи из `packages` в `project.yaml`. В примере проект уже использует Fix и UI/UX.

```bash
PACKAGES=(aif-fix aif-ui-ux)
for package in "${PACKAGES[@]}"; do
  "$BIN" --project "$AUTHORITY" project workflows update "$package" \
    --repository "$PROJECT" --ref "$TARGET_COMMIT"
done

python3 -B "$SOURCE/tools/install_composition_contracts.py" \
  --binary "$BIN" --project "$AUTHORITY"
"$BIN" --project "$AUTHORITY" project runners update --repository "$PROJECT"
git -C "$PROJECT" status --short
```

`update` берёт исходник из `origin`. Если исходник находится в форке, сначала сделайте целевой коммит доступным там. Для смены источника используйте чистую установку. Явный `--ref` нужен, потому что без него Pri-Fly использует записанную ссылку.

Если Pri-Fly сообщает `project_workflow_modified`, сохраните правки к поставляемым файлам. Перенесите нужное поведение в проектное расширение или в собственный workflow. Для ручной установки или неподдерживаемого профиля используйте чистую установку ниже.

### Чистая установка для старого профиля или исходника без origin

Создайте отдельный checkout и новый каталог состояния. Этот путь подходит для `/1`, `/2`, ручных установок и перехода на другой источник. Исходный checkout и его Run остаются доступны по прежним путям.

В примере используются пути runner для `codex-cli`. Для `codex-app` укажите `.agents/skills/prifly-run`. Для `claude-code` укажите `.claude/skills/prifly-run`. Задайте `NEW_PROJECT` и `NEW_AUTHORITY` как новые абсолютные пути.

```bash
NEW_PROJECT=/absolute/path/to/new-project-checkout
NEW_AUTHORITY=/absolute/path/to/new-project-authority
RUNNER=.codex/skills/prifly-run

git clone --no-local "$PROJECT" "$NEW_PROJECT"
git -C "$NEW_PROJECT" switch -c prifly-modern
if test -d "$NEW_PROJECT/.prifly"; then
  mv "$NEW_PROJECT/.prifly" "$SCRATCH/prior-profile"
fi
if test -d "$NEW_PROJECT/$RUNNER"; then
  mv "$NEW_PROJECT/$RUNNER" "$SCRATCH/prior-runner"
fi

PROJECT="$NEW_PROJECT"
AUTHORITY="$NEW_AUTHORITY"
"$BIN" project init --repository "$PROJECT" --state-root "$AUTHORITY" --host "$HOST"

for package in aif-fix aif-ui-ux; do
  "$BIN" --project "$AUTHORITY" project workflows add "$SOURCE" \
    --repository "$PROJECT" --path "$package" --name "$package" --ref "$TARGET_COMMIT"
done
python3 -B "$SOURCE/tools/install_composition_contracts.py" \
  --binary "$BIN" --project "$AUTHORITY"
```

Замените список в цикле на нужные пакеты. Перенесите только используемые настройки в новый `project.yaml`. Проверьте названия запусков, разрешения и проектные команды. Для правил имени worktree настройте подходящий профиль `/4` или `/5`. Верните критерии в `$RUNNER/PROJECT.md` и зарегистрируйте нужные исполняемые файлы через `project local set`. Используйте прежний checkout и копии в `SCRATCH` как источник настроек.

## 4. Перенести проектные настройки

1. Сверьте каждый сохранённый `extend.yaml` с одноимённым файлом в `$SOURCE`. Перенесите нужные поля в `prifly-extension/5`. Проверьте `profile`, `settings`, `exclude`, вставки и их привязки. Сохраните свои файлы в `project/`. Pri-Fly сохраняет прежний overlay даже при `extend_upstream_changed`.
2. В проектных компонентах Classic и Fix, которые получают исходную задачу, используйте `{{schema_task}}`. Сохраните предел в `project/compile-values.yaml`. [Пример настройки предела](../examples/task-description-limit/README.md).
3. Если Fix напрямую вызывал `ui.review-for-change`, перенесите вставку на [пример Fix → UI/UX](../examples/fix-uiux/README.md#подключить-uiux). Перенесите `imports`, `references`, `execution_bindings`, запись `extensions` и файлы примера в `project/`. Оставьте одну активную вставку в `before-quality`. Укажите среду проекта в `uiux-configuration.json`. Шаг `prepare-uiux` передаёт полный текст через схему `review-task`. Для отдельного запуска UI/UX используйте [самостоятельный пример](../examples/review-ui-ux/README.md).
4. Для W6 выполните [preview и apply текущего установщика](../examples/review-uiux-extensions/README.md) после переноса overlay. Сверьте точки вставки и сгенерированные файлы с настройками проекта.

Проверьте изменения и сохраните настройки в Git. Запуск с `--workspace worktree` читает конфигурацию из коммита.

## 5. Проверить новый Run

Соберите каждый изменённый пакет. Затем подготовьте запуск с его реальными входами, командами проверок и разрешениями. В примере ниже имя пакета и запуска — `aif-fix`, профиль пакета — `default`.

```bash
"$BIN" --project "$AUTHORITY" project compile --repository "$PROJECT" \
  --package aif-fix --host "$HOST" --package-profile default --output "$SCRATCH/compiled-fix"

TASK="$SOURCE/examples/fanout-fix/task.json"
LAUNCH=(--repository "$PROJECT" --launch aif-fix --host "$HOST"
  --workspace worktree --package-profile default --input "task=$TASK"
  --preflight-answer 'short_checks="python3 -m unittest discover -s tests"'
  --preflight-answer 'gate_warnings="ignore"' --runtime-answer fix_plan_execution=true)
"$BIN" --project "$AUTHORITY" project questionnaire "${LAUNCH[@]}" --prepare --json
START_DIGEST=sha256:REPLACE_WITH_REVIEWED_LAUNCH_DIGEST
"$BIN" --project "$AUTHORITY" project start "${LAUNCH[@]}" \
  --expected-launch-digest "$START_DIGEST" --json
```

Для своей задачи замените `TASK` путём к вашему JSON. Замените `short_checks` командой вашего проекта. Для подключённого UI/UX добавьте нужные разрешения из его примера в `LAUNCH`. Добавьте `--naming-input`, если этого требуют правила имени worktree. Просмотрите сводку. Подставьте её полный `review_digest` в `START_DIGEST`. Затем выполните `start`. Если изменили конфигурацию или аргументы, заново подготовьте сводку.

Возьмите входы и параметры запуска из примера вашего пакета. Пакеты уже установлены после шага 3.

- [Classic](../examples/task-description-limit/README.md#подготовка-и-самостоятельный-запуск)
- [Feature](../examples/small-feature/README.md)
- [Fanout](../examples/fanout-fix/README.md)
- [Review Evidence и UI/UX](../examples/review-ui-ux/README.md)
- [OpenClaw Test Audit](../examples/test-audit/README.md)

Для поддерживаемого `continue` берите ID исходного Run, созданного после перехода, и готовьте новую сводку. Для Fanout подготовьте новый Run. История старого проекта остаётся в прежнем каталоге состояния. Процедура [вывода старой сборки](../examples/compiled-versions/README.md#вывод-старой-сборки-после-обновления) описывает отдельную операцию с точными версиями.
