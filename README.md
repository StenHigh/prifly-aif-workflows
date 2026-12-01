<h1 align="center">Pri-Fly workflows</h1>

[Выпуск v1.60.0](docs/releases/modern-workflow-contracts.md) обновляет форматы всех восьми workflow.
[Руководство по переходу](docs/upgrade-workflows.md) помогает перенести настройки существующих проектов.

<p align="center">
  Сценарии разработки и проверки для
  <a href="https://github.com/StenHigh/prifly">Pri-Fly</a>:
  маршруты AI Factory для полного цикла, небольших фичей и исправления багов,
  проверка готовых изменений и независимый аудит тестов по OpenClaw.
</p>

<p align="center">
  <a href="https://github.com/StenHigh/prifly-aif-workflows/actions/workflows/verify.yml"><img src="https://github.com/StenHigh/prifly-aif-workflows/actions/workflows/verify.yml/badge.svg" alt="verify"></a>
  <a href="https://github.com/StenHigh/prifly-aif-workflows/tags"><img src="https://img.shields.io/github/v/tag/StenHigh/prifly-aif-workflows?label=release&amp;color=1f6feb" alt="latest tag"></a>
  <img src="https://img.shields.io/badge/pri--fly-%E2%89%A5%200.13.98-00ADD8" alt="Pri-Fly ≥ 0.13.98">
  <img src="https://img.shields.io/badge/hosts-codex--cli%20%C2%B7%20codex--app%20%C2%B7%20claude--code-4b5563" alt="hosts">
</p>

<p align="center">
  <a href="#как-выбрать-workflow">Выбор workflow</a> ·
  <a href="#установка-в-проект">Установка</a> ·
  <a href="#что-нужно-целевому-проекту">Требования</a> ·
  <a href="#настройка-командой">Настройка</a> ·
  <a href="examples/README.md">Примеры</a> ·
  <a href="#версии">Версии</a> ·
  <a href="#проверки">Проверки</a> ·
  <a href="https://github.com/StenHigh/prifly-workflows">Каталог сценариев</a> ·
  <a href="https://github.com/StenHigh/prifly">Pri-Fly</a>
</p>

<p align="center">
  <img src="assets/readme/hero.jpg" alt="Шаги AI Factory от aif-plan до aif-commit грузятся на борт: каждый шаг — sealed package Pri-Fly" width="100%">
</p>

## Как выбрать workflow

Начните с задачи: написать новую функциональность, исправить конкретный баг
или проверить уже готовую работу. Каждый workflow запускается отдельно;
его входы и настройка описаны в README соответствующей папки.

| Workflow | Когда выбирать | Что получите |
|---|---|---|
| [`aif-classic`](aif-classic/README.md) | Нужен полный канонический цикл автора AI Factory, с проработкой плана перед реализацией. | План и его улучшение → реализация → проверка требований, безопасности и ревью со вторым читателем → commit при успешной приёмке. |
| [`aif-profiled`](aif-profiled/README.md) | Нужен цикл classic с настройкой моделей для разных этапов и отдельными сессиями для части задач. | Тот же маршрут с запросами профилей моделей и отчётом об их исполнении. Модели задаёт проект; возможность их выбрать зависит от хоста. |
| [`aif-feature`](aif-feature/README.md) | Нужна одна небольшая новая фича с понятными границами и критериями: например, поле формы или опция API. | Короткий план → реализация → заданные проверки и ревью → локальный commit. Найденные дефекты исправляются в пределах лимита, после каждого исправления все проверки повторяются. |
| [`aif-fix`](aif-fix/README.md) | Уже есть конкретное неправильное поведение; можно описать, что происходит и что должно происходить. | Воспроизведение и исправление бага → проверки и ревью → commit. При необходимости создаётся fix-план; после исправлений проверки повторяются. |
| [`aif-review-evidence`](aif-review-evidence/README.md) | Код уже написан, и нужно проверить его по явному списку требований: тесты, обработка ошибок, совместимость или другие условия приёмки. | Отчёт по каждому пункту со свидетельствами проверки и привязкой к проверенному состоянию кода. Пропуски и недоступные обязательные проверки останавливают приёмку. |
| [`openclaw-test-audit`](openclaw-test-audit/README.md) | Нужно проверить качество новых или изменённых тестов задачи: защищаемое поведение, регрессии, дублирование и зависимость от реализации. | Отдельный read-only аудит с отчётом; без изменений тестовых путей — явный skip без AI-сессии. Разработчики могут подключить компоненты через свой `extend.yaml`. |
| [`aif-ui-ux`](aif-ui-ux/README.md) | Интерфейс уже реализован; нужно проверить внешний вид и пользовательские сценарии в браузере, например мобильную форму, клавиатурную навигацию или состояние ошибки. | Подготовленная тестовая среда, отдельные UI- и UX-отчёты по заданным экранам и действиям, затем освобождение созданных ресурсов. Настройку среды предоставляет проект. |
| [`aif-fanout`](aif-fanout/README.md) | План уже есть; перед реализацией нужно найти пропуски и риски и выбрать, какие предложения принять. | Два параллельных разбора плана — полнота и риски → выбор разработчика → применение принятых улучшений к плану. |

**Для небольшой фичи** в `aif-feature` заранее задайте объём работы и условия
приёмки. Профиль `backend` проверяет код, а `frontend` дополнительно включает
UI/UX-проверки в браузере. По умолчанию допускаются три полных круга проверок.
При слишком широком объёме, недоступной обязательной проверке или исчерпании
лимита workflow останавливается с причиной и сохраняет сделанную работу.

**После отмены пишущего шага** Pri-Fly ≥0.13.81 поддерживает reviewed recovery
для прежнего `aif-feature`: осмотр эффектов → `run resolve` → prepare и новый
Run с повтором writer и проверок. Для partial-плана требуется отдельное решение
владельца; [команды и границы](examples/small-feature/README.md#продолжение-после-отмены-пишущего-шага).

**Для работы из очереди задач** есть [native queue → aif-feature](examples/native-queue/README.md):
исходная задача связывается с Run и его продолжением, а завершение задачи
владелец подтверждает после просмотра результатов. Пример включает отдельные
входные JSON, команды и изолированную проверку на released Pri-Fly; новый
workflow или отдельная очередь не добавляются.

**Для пилота эпика** отдельный запуск `epic-classic` включает серии ревью
с решениями в чате. Pri-Fly сохраняет Run при ожидании ресурса и ответа.
Проект подтверждает слияния GitLab перед допуском зависимой задачи.
[Настройка и команды](examples/classic-epic/README.md).

**Для приёмки внутри своего workflow** используйте [review/UI/UX через `extend`](examples/review-uiux-extensions/README.md). Три варианта W6 проверяют текущий Run перед commit. W6 **3.3.0** использует общие схемы **2.0.0**.

**Для проверки готовых изменений** `aif-review-evidence` и `aif-ui-ux`
возвращают отчёты и итог приёмки; исправление кода и commit остаются отдельным
действием. Их компоненты уже используются внутри `aif-feature`, где проверка
связана с реализацией и повторяется после исправлений. Для браузерных проверок
понадобится [контракт тестовой среды проекта](docs/product-review-environment.md).

В рабочем дереве Classic и Profiled 3.6.0 используют решение владельца из Pri-Fly 0.13.101.
После лимита одно согласие разрешает одно ревью исправленного SHA в исходном Run.
Для этого кандидата берите пакеты из одного checkout. Для каталожной установки ниже указаны опубликованные версии.
[Запуск и ответ владельца](examples/review-limit/README.md) · [Руководство кандидата](docs/releases/review-limit.md).

**Выпуск v1.60.0** включает Classic и Profiled **3.4.0** и Fix **3.2.0**.
Для запуска используйте Pri-Fly **0.13.98**. Проект задаёт предел описания в
`project/compile-values.yaml` установленного workflow. Значение по умолчанию — 12 000 Unicode-символов.
Проектные компоненты читают схему задачи через `{{schema_task}}`.
[Руководство выпуска](docs/releases/modern-workflow-contracts.md) · [Готовые входы](examples/task-description-limit/README.md)

Выпуск использует один самостоятельный пакет схем **2.0.0**. Все восемь пакетов используют формат папки `/3` и расширения `/5`. Fix вызывает публичный UI/UX из `before-quality` через один типизированный шаг. [Пример Fix](examples/fix-uiux/README.md)

| Вариант | Контракт описания задачи | Подключение |
| --- | --- | --- |
| Classic, Profiled и Fix из v1.60.0 | Собственная схема task 1.2.0 с проектным пределом | [Самостоятельный запуск и обновление](examples/task-description-limit/README.md) |
| W6 project-copy bundle 3.3.0 | Проверяет текущий кандидат перед commit в Classic или Profiled | [Отдельное opt-in подключение](examples/review-uiux-extensions/README.md) |
| Public UI/UX 3.0.0 | Общий `review-task`, полный текст и контрольная сумма задачи Fix | [Публичный UI/UX внутри Fix](examples/fix-uiux/README.md) |

**Выпуск v1.57.0: unified composition `/5`.** Classic/profiled/fix/UIUX2.0.0
используют public imports, scoped points и общую exact schema dependency.
Нужны Pri-Fly **0.13.86** и явная установка пакета общих схем.
[Примеры](examples/unified-composition/README.md),
[границы приёмки](docs/changes/adopt-unified-composition-v5/design.md),
[release guide](docs/changes/adopt-unified-composition-v5/release-guide.md).
[v1.57.0 опубликован](https://github.com/StenHigh/prifly-aif-workflows/releases/tag/v1.57.0).
Каталог закрепляет пять изменённых пакетов; остальные три pins прежние.
[Core #15](https://github.com/StenHigh/prifly/issues/15) исправлен в v0.13.86;
опубликованный бинарник прошёл именованный native запуск.

**Выпуск v1.56.0, issue #7.** Verify `fail/no_work` завершает classic/profiled
как `completed/rejected` без обязательного gate. Continue повторяет verify на сохранённом дереве.
[Контракт и приёмка](docs/changes/handle-verify-no-work/acceptance.md),
[release guide](docs/releases/v1.56.0.md), [команды](examples/classic/README.md).
Tag/source1985ae1 опубликован; каталог79f01ce обновляет classic/profiled. Все три CI jobs PASS.

**Выпуск v1.55.0.** Читаемые fanout/fix, review/UI/UX/feature и test-audit.
24 точные пары сборок до bump и34 неизменённых Markdown instruction strings.
[Guide и версии](docs/releases/v1.55.0.md), [приёмка](docs/changes/improve-workflow-authoring-readability/remaining-acceptance.md).
Tag/source42e60de и центральный каталогe2ba0ed опубликованы; все три CI jobs PASS.

**Выпуск v1.54.0.** Читаемые исходники `aif-classic@1.48.0` и штатный
`aif-profiled@1.49.0`: блочный YAML, Markdown verify bridge и README-карты.
Маршруты и instructions сохранены; ускорение чтения не измерялось.
[Change и приёмка](docs/changes/improve-workflow-authoring-readability/acceptance.md),
[release guide](docs/releases/v1.54.0.md), [готовый пример](examples/classic/README.md).

**Выпуск v1.53.0.** Добавлен `openclaw-test-audit@1.0.0` — самостоятельный
аудит изменённых тестов по адаптированному checklist OpenClaw. Требует Pri-Fly
**0.13.77** и Python 3; AI Factory skills не нужны. Семь прежних пакетов сохраняют
содержимое и версии. [Установка и границы выпуска](docs/releases/v1.53.0.md).
Готовые [конфиги Python/Node/monorepo и команды запуска](examples/test-audit/README.md),
[opt-in подключение через extend.yaml](examples/test-audit-extension/README.md).

**Выпуск v1.52.0.** В каталоге доступны `aif-review-evidence@1.0.0`,
`aif-ui-ux@1.0.0` и `aif-feature@1.2.3`. Для review/UI/UX нужен Pri-Fly
**0.13.76**, для feature — **0.13.77** и новее. Выпуск проверен на **0.13.77**.
[Установка, обновление и состав выпуска](docs/releases/v1.52.0.md),
[примеры небольшой фичи](examples/small-feature/README.md).

**Перед объединением веток** можно подключить
[проектный пример приёмки результата интеграции](examples/verified-integration/README.md).
Он проверяет объединённый код готовой фичи и точного commit целевой ветки в
отдельной копии. По умолчанию возвращает отчёт; локальное объединение и Draft MR
выбираются отдельными режимами. Правила расширений и публикации — в
[integration guide](docs/verified-integration.md).

**Параллельное backend-ревью** можно явно подключить в `aif-feature`:
после обычных проверок безопасность и code review выполняются в отдельных
CLI-сессиях, затем workflow ждёт обоих перед решением об исправлении.
Нужны Pri-Fly 0.13.77 и подключённый host adapter. По умолчанию маршрут остаётся
последовательным. Для frontend есть отдельный opt-in `parallel-ui-ux`: UI и UX
работают в свежих CLI-сессиях с отдельными browser contexts и identities после
обычных проверок и code review. Режим поддерживает1–3 полных круга; нужен
проверенный адаптер проекта;
[подключение и ограничения](docs/parallel-ui-ux.md).
[Настройка и границы](aif-feature/README.md#опциональное-параллельное-backend-ревью).

Этот репозиторий — workflow repository для каталога
[`StenHigh/prifly-workflows`](https://github.com/StenHigh/prifly-workflows).
Pri-Fly сам не поставляет product workflows: он остаётся движком, а сценарии
AI Factory развиваются здесь.

## Установка в проект

[Переход существующего проекта на новые версии](docs/upgrade-workflows.md) описывает обновление пакетов и настройку новых запусков.

Для выпуска v1.60.0 используйте официальный Pri-Fly **0.13.98**.

```sh
prifly project workflows add aif-classic          # запись официального каталога
prifly project workflows add aif-fanout
prifly project workflows add aif-profiled
prifly project workflows add aif-fix              # требуется общий пакет схем
prifly project workflows add aif-review-evidence  # проверка готового кода
prifly project workflows add aif-ui-ux            # требуется общий пакет схем
prifly project workflows add aif-feature          # небольшая новая фича
prifly project workflows add openclaw-test-audit  # аудит тестов; без AI Factory skills
# или напрямую из этого репозитория
prifly project workflows add StenHigh/prifly-aif-workflows --path aif-feature --ref v1.60.0
```

Команда копирует папку в `.prifly/workflows/aif-classic/`, объявляет package и
launch в `.prifly/project.yaml` и записывает `origin` с exact commit. Ничего не
исполняется и не становится trusted: доверие package решается при
`prifly project start`.

Для Classic, Profiled, Fix и UI/UX установите общий пакет схем до compile и prepare.
`WORKFLOW_SOURCE` — отдельный checkout v1.60.0.
`PRIFLY_AUTHORITY` — существующая authority целевого проекта из его local settings.

```sh
WORKFLOW_SOURCE=/absolute/prifly-aif-workflows-v1.60.0
PRIFLY_AUTHORITY=/absolute/project-authority
git clone --branch v1.60.0 --depth 1 \
  https://github.com/StenHigh/prifly-aif-workflows.git "$WORKFLOW_SOURCE"
python3 "$WORKFLOW_SOURCE/tools/install_composition_contracts.py" \
  --binary "$(command -v prifly)" --project "$PRIFLY_AUTHORITY"
```

Каталог копирует только выбранную папку workflow. Он не копирует `contracts/`
и `tools/`, не импортирует зависимость и не меняет старые Runs.
[Руководство выпуска](docs/releases/modern-workflow-contracts.md) описывает обновление и миграцию проектных компонентов.

В Pri-Fly 0.13.76 runner `prifly-run` может предложить workflow по описанию
задачи и установленным сценариям. Пользователь выбирает workflow и просматривает
подготовленный запуск. После обновления бинаря выполните
`prifly project runners update --repository .`; соседний `PROJECT.md`
с критериями проекта сохраняется.

Для исторических клиентов используйте совместимый старый tag, а не папки2.0.0.
Исторический способ для Pri-Fly `v0.5.0` и старше — вручную:

```sh
cp -R aif-classic <repo>/.prifly/workflows/aif-classic
```

```yaml
# <repo>/.prifly/project.yaml
packages:
  aif-classic:
    source: .prifly/workflows/aif-classic
launches:
  aif-classic:
    title: AI Factory classic development workflow
    description: Canonical AI Factory development workflow with bounded plan improvement.
    kind: workflow
    workflow: .prifly/workflows/aif-classic/workflow.yaml
```

Имя установленной папки должно совпадать с именем папки здесь:
`decision_catalog` в `aif-classic/workflow.yaml` ссылается на
`.prifly/workflows/aif-classic/decisions/...`.

## Что нужно целевому проекту

- Для `openclaw-test-audit` нужны Python 3 и выбранный coding host. Checklist
  встроен в пакет; AI Factory/OpenClaw skills устанавливать не требуется.
- Навыки AI Factory, установленные для выбранного host: `aif-warmup`,
  `aif-plan`, `aif-improve`, `aif-implement`, `aif-verify`, `aif-security-checklist`,
  `aif-review`, `aif-commit` для `aif-classic` и `aif-improve` для
  `aif-fanout`. Для `aif-fix`: `aif-warmup`, `aif-fix`,
  `aif-security-checklist`, `aif-review`, `aif-commit` (AI Factory 2.19.0). Context YAML закрепляет bytes только из skills root того host,
  который передан compiler-у (`.codex/skills`, `.agents/skills` или
  `.claude/skills`); host не угадывается по папкам. Закрепление навыка не тянет
  за собой его собственные `references/**`, поэтому `aif-improve/references/`
  (`LIST-MODE.md`, `CHECK-MODE.md`, `EXAMPLES.md`, `VALIDATOR.md`) закреплены
  отдельными контекстами и обязаны присутствовать в skills root: иначе
  компиляция отказывает сразу, а не исполнитель упирается в отсутствующий файл
  посреди прогона.
- Runner `prifly-run`, созданный `prifly project init`. Он спрашивает
  `worktree` или `checkout`, профиль выбранного workflow (например,
  `fast|full|ultra` в classic или `backend|frontend` в feature), решения
  перед запуском и policy, затем вызывает `project start`.
- [`aif-classic/decisions/INVENTORY.md`](aif-classic/decisions/INVENTORY.md)
  закрепляет SHA-256 upstream skills, под которые описан decision catalog.
  Другая версия skills требует ревизии inventory.

## Настройка командой

Для штатных настроек команда правит `extend.yaml` установленной папки;
`prifly project workflows update` сохраняет его byte-for-byte. Свои компоненты
добавляются отдельно в project files, как в W6 recipe ниже.

**Но `remove` его удаляет, и молча.** Измерено: `project workflows remove`
сносит папку целиком вместе с вашим `extend.yaml`, а следующий `add` кладёт
шаблон пакета. `add` поверх объявленной папки при этом отказывает
(`project_workflow_exists`) — то есть сам по себе он ничего не затирает, потеря
происходит на `remove`. Это важно для тех, кому `update` недоступен: он
отказывает `project_workflow_modified`, если вы накладываете на папку свои
файлы, и тогда единственный путь обновления — `remove` + `add`. **Сохраняйте
`extend.yaml` до `remove`**, копию делают только те, кто знает.

Для вывода старой **собранной версии из authority** используйте `package remove`.
Authority — каталог состояния Pri-Fly, заданный через `--project`.
Это другая команда: она не удаляет установленную папку workflow.
Дождитесь завершения зависимых Run. Сохраните исходники и настройки для нужного continue.
Выберите точную старую версию из `package list`; авторская версия не заменяет версию сборки.

```sh
AUTHORITY=/absolute/path/to/prifly-state
OLD_PACKAGE_ID='aif:package/classic'
OLD_BUILD_VERSION='REPLACE_WITH_EXACT_OLD_VERSION_FROM_PACKAGE_LIST'
"$RELEASED_PRIFLY" --project "$AUTHORITY" run list --limit 100
"$RELEASED_PRIFLY" --project "$AUTHORITY" package list
"$RELEASED_PRIFLY" --project "$AUTHORITY" package remove \
  --id "$OLD_PACKAGE_ID" --version "$OLD_BUILD_VERSION" \
  --reason 'Retire the old edition after dependent Runs finish'
```

Подставьте реальные `AUTHORITY`, `OLD_PACKAGE_ID` и `OLD_BUILD_VERSION` перед удалением.
`RELEASED_PRIFLY` указывает на официальный бинарник Pri-Fly.
Если Run удерживает пакет, команда отказывает; сохраните пакет до разрешения зависимости.
`package remove` освобождает записи пакета в реестре; `package restore` возвращает ту же версию.
`package revoke` предназначен для отзыва доверия: он блокирует старые pins и необратим.
Не используйте `revoke` для штатного обновления или устранения конфликта версий.

В `aif-classic` доступны `profile: fast|full|ultra` (reviewed default),
`settings` для лимитов improve и `exclude: [improve, verify, security, review]`.

Состав гейта (`gate_checks` в `answers.preflight` или на старте) исполняется в
рабочей копии захода — новом worktree по базовому коммиту. В ней есть только
tracked-файлы: всё из `.gitignore` (каталог с инструментами, кэши, vendor,
`node_modules`, локальные бинари) отсутствует. Проверка, которая берёт
инструмент из такого каталога, останавливается до первой проверки с
`Error 127` — измерено на `make ci-check` с компилятором из `.tools/`.
Называйте инструмент в `gate_checks` так же, как это делает ваш CI, либо
ставьте зависимости в дереве захода до проверки.

`extend.yaml` не только вычитает: `extensions` добавляет ваш собственный шаг в
маршрут, не форкая пакет, поэтому `project workflows update` продолжает
приезжать. Вставка объявляется в ребро графа — `between: {from: X, to: Y}`, —
и это сильнее, чем «после X»: нельзя молча оторвать хвост графа, потому что вы
обязаны назвать, что было дальше. `workflow` и `step` — короткие имена
компонентов: хвост `id` после последнего `/`, который может отличаться от имени
файла. На Pri-Fly 0.13.76 вставляемый шаг может получить **один** `input_bindings`
из уже произведённого output с той же exact schema. Несколько inputs или сложный
цикл оформляются отдельным workflow graph. [Standalone example и именованные
отказы](docs/verified-integration.md#одна-привязка-в-extendyaml) проверяют этот
контракт, сохраняя эталонные classic/profiled templates. Полный рабочий
пример — `examples/authoring/extension-authoring-reference.yaml` в репозитории
Pri-Fly, а с Pri-Fly новее `v0.7.0` форму отдаёт `prifly schema extension-v1`.

С Pri-Fly0.13.78 `authoring: prifly-extension/2` поддерживает также `call` с несколькими typed inputs и outcomes. Callee разрешается в том же local bundle; установка двух standalone пакетов не создаёт import. [W6 recipe](examples/review-uiux-extensions/README.md) показывает явные project-owned файлы, preview/apply и ограничения update.

Подробности classic — в [`aif-classic/README.md`](aif-classic/README.md).

## Версии

Baseline восьми пакетов повторно проверен на **Pri-Fly0.13.82**
(2026-10-31): compile/compatibility и component contracts.
[Предыдущие изменения движка](docs/changes/engine/release-0.13.79.md) и [текущая квалификация W6](docs/changes/add-review-uiux-call-extensions/acceptance.md).
Минимальные версии ниже сохраняются. Новая порция classic/profiled описана в change issue #6.

`aif-fix` добавлен в v1.51.0; **v1.51.1 / пакет 1.0.1** исправляет
маршрутизацию usable blocked gate и объясняет формат пустых declared answers.
**v1.51.2 / пакет 1.0.2** уточняет: verdict описывает пригодность отчёта,
а `gate.status` — результат и доступность проверок. Usable blocked gate
возвращается с `pass` и останавливает Run как `partial`.
[README пакета](aif-fix/README.md) описывает входы, решения, две политики
fix-плана и resume; [инструкция пилоту](docs/pilot-aif-fix-v1.51.0.md) — установку
и сценарии приёмки. Запись каталога — [официальный каталог](https://github.com/StenHigh/prifly-workflows/blob/main/catalog.yaml).

- Tag репозитория `vX.Y.Z` — то, на что указывает каталог (`ref` + pinned
  `commit`).
- Каждое изменение папки поднимает `package.version` в её `workflow.yaml`:
  Pri-Fly считает тот же `id@version` с другими bytes конфликтом identity, а не
  обновлением. Обновление без bump ломает следующий `project start` в проекте,
  который уже seal-ил прежнюю версию.
- Совместимость с Pri-Fly: папки проверяются CI против latest stable release
  Pri-Fly; изменение YAML authoring contract Pri-Fly требует новой версии здесь.
  С `v1.38.0` нужен Pri-Fly не ниже `0.13.31`: шаги `verify` и `review` несут
  materialise-only binding плана (StepDefinition v8), и более старый движок
  отказывает на compile — `schema_invalid at /workspace_trees/0 … requires
  output_port`.
  `aif-profiled` нужен Pri-Fly не ниже `0.13.43` (`model_profile`, v9,
  `model_profiles` в `extend.yaml`).
  С `v1.45.0` все пакеты, кроме `aif-fanout`, требуют Pri-Fly не ниже `0.13.55`:
  вердикт `blocked` (WorkflowRevision v6, `core:schema/step-result@2.0.0`, шаг
  гейта на StepDefinition v10). На 0.13.50–0.13.52 шаги гейтов не собираются
  (`schema_invalid at /outputs/gate/required_for/2`), на 0.13.53–0.13.54
  собираются, но Run не проходит verify.
  С `v1.47.0` `aif-classic` и `aif-profiled` требуют Pri-Fly не ниже `0.13.61`:
  `resumable` (WorkflowRevision 8). Пакеты продолжения `v1.46.0` удалены.
  С `v1.48.0` — не ниже `0.13.64`: шаг security читает дерево Run
  (`repository_workspace: read_only`, StepDefinition v13). До этого задача
  security не называла дерево вовсе, и в режиме `worktree` хост мог проверять
  исходную копию проекта вместо кода, написанного Run.
  С `v1.49.0` `aif-classic` и `aif-profiled` закрепляют `core:policy/local@4.0.0`
  (есть в Pri-Fly с 0.13.56): она допускает `external_write`, и проектный шаг,
  вставленный через `extend.yaml`, может честно объявить внешнюю запись (Docker
  и т. п.). Собственные шаги пакета не меняются. Смена политики меняет
  контракт каждого графа, поэтому Run, начатый на более ранней редакции,
  после обновления возобновляется только с `--from-stage improve` (improve и
  implement пройдут заново) — иначе `recover_prefix_changed`. Незавершённые Run
  лучше довести или возобновить до обновления.
  С `v1.50.0` `changed_files` в `aif:schema/implementation` — до 10 000 путей
  (было 200): механическая правка на 282 файла не сдавалась, и Run терялся.
  Run, отвергнутый на `implement` из-за этого предела, после обновления
  возобновляется тем же launch: warmup, plan, improve переносятся, implement
  повторяется.
- `aif-profiled/` не правится руками: `python3 tools/derive_profiled.py`
  переписывает его из `aif-classic/`, `--check` говорит, разошлись ли они;
  `tests/test_folders.py` держит то же самое.

## Возобновление: `project continue` тем же launch

С `v1.47.0` Run `aif-classic` или `aif-profiled`, который закончился `partial`
или `rejected` либо был отменён, возобновляется **тем же workflow** с места
остановки (`resumable` в `workflow.yaml`, WorkflowRevision 8, Pri-Fly ≥ 0.13.61).
Отдельных пакетов продолжения и программ больше нет.

```sh
prifly project continue --repository . --launch aif-classic --source-run RUN --host HOST --prepare
# показать владельцу: откуда возобновляется, что переносится, какое дерево
prifly project continue --repository . --launch aif-classic --source-run RUN --host HOST \
  --expected-launch-digest DIGEST
```

Это вся команда на Pri-Fly ≥ 0.13.62: ответы анкеты, профиль, дерево и его режим
берутся из исходного Run. `--host` — нет: он называет, кто исполняет
возобновлённый Run, и без него пакет, читающий навыки хоста, не собирается
(`project_compile_host_required`). На 0.13.61 нужно было передать те же ответы и держать
`workspace: worktree` у launch в `.prifly/project.yaml`; с 0.13.62 это не нужно
(не мешает), а `--workspace` при возобновлении — отказ `resume_input_override`.

- **Точка** — стадия, чей результат привёл Run к концу (partial у verify — сам
  `verify`), у отменённого — отменённая стадия. `--from-stage STAGE` начинает с
  более ранней принятой стадии корня. Стадии до точки переносятся, если их
  контракт не менялся; `verify`/`review` повторяются целиком.
- **Дерево** исходного Run передаётся как есть, с незакоммиченным. Гейты судят
  дерево и HEAD, а не записанную реализацию: мосты это говорят.
- **Ответы анкеты и профиль модели** — исходного Run; переданные явно сверяются
  с ними (`recover_context_changed` при расхождении).
- Исходный Run без дерева, а workflow его требует — `recover_workspace_missing`.
- Деревья Runs, не закончившихся `succeeded`, не освобождаются следующим
  запуском: `claim list` / `claim release`.

Живой проход держат ворота: `run_check.py --resume` — Run кончается `blocked` на
verify и возобновляется с verify; `--resume --verdict cancelled` — то же для
отменённого.

## Обновление до v1.45.0: вставки из `extend.yaml`

**Нужен Pri-Fly не ниже 0.13.55.** На 0.13.53 и 0.13.54 пакет собирается и
стартует, но Run с включённым verify останавливается у гейта: 0.13.53 не выдаёт
ему Attempt (`schema_invalid at /output_contracts/gate/required_for/2`), 0.13.54
не принимает отчёт `blocked` (`schema_invalid at /verdict`). На 0.13.55 Run
проходит verify и с `pass`, и с `blocked` — это держат пятые ворота
(`tests/probes/run_check.py`).

С `v1.45.0` корень `aif-classic` и `aif-profiled` — на WorkflowRevision v6, и
каждая вставка из `extend.yaml` обязана ответить за `blocked`. Касается ли это
проекта:

```sh
grep -c impossible_verdicts .prifly/workflows/*/extend.yaml
```

Ноль в файле, где есть `extensions:` со вставками, — `project compile` и
`project start` после обновления откажут:

```text
missing_handler at /definition/stages/<вставка>/on/blocked: this stage does not
say where blocked leads: add on.blocked or list blocked in impossible_verdicts
```

Ответ — строка в каждой вставке, шаг которой на `step-result@1.0.0`:

```yaml
    on: {pass: done, needs_revision: abandoned, fail: abandoned, no_work: abandoned}
    impossible_verdicts: [blocked]
```

**Правка и обновление — один коммит, и раньше не получится.** На пакете до
`v1.45.0` та же строка отвергается: `this workflow is at revision 4, which answers
for pass, fail, needs_revision, no_work; "blocked" is not one of them`. Порядок:
`prifly project workflows update <пакет>` (он сохраняет ваш `extend.yaml`), затем
строка в каждую вставку, затем один коммит. Оба отказа замерены на Pri-Fly
0.13.53 против `v1.44.0` и `v1.45.0`.

Вставка, которая сама умеет отличить «зависимость недоступна» от «проверка
упала», может вместо этого вернуть `blocked`: её шаг переходит на
`core:schema/step-result@2.0.0`, а вставка ведёт `blocked` туда, где Run должен
остановиться.

## Вердикты: WorkflowRevision v4 и v6

Графы, где работает гейт (корень, `verify-once`, `review-once`), объявлены на
`WorkflowRevision v6`: набор вердиктов шага закрыт (`pass`, `fail`,
`needs_revision`, `no_work`, `blocked`). Остальные графы и `aif-fanout` — на
`v4`, где вердиктов четыре. На обеих ревизиях каждый шаговый узел обязан
сказать, куда ведёт каждый вердикт. Незамаршрутизированный вердикт не отвергается
при приёме — отчёт принимается, шаг завершается, а затем падает маршрутизация с
диагностикой `unhandled_verdict`, унося весь прогон вместе с уже сделанной
работой. Полнота — единственная защита от этого, и её проверяет компилятор.

Ревизия запрашивается явной строкой `schema_version` в `workflow.yaml`.
Выведенная ревизия по построению низшая из возможных и сама не поднимется.
**Явная ревизия — обязательство навсегда:** каждый узел, добавленный позже, тоже
обязан быть полным, иначе пакет не соберётся. Для нас это и есть цель — сторож
переезжает из теста в компилятор, — но копирующему этот образец лучше знать об
этом заранее.

`blocked` — «проверить не удалось»: зависимость, нужная проверке, недоступна, и о
работе ничего не сказано. Его возвращают только гейты verify, security и review
(`step-result@2.0.0`, `gate` обязателен и при `blocked`). Узел гейта ведёт его в
finish, несущий `gate` со `status: blocked`: не в починку, которой нечего чинить,
и не обратно на ту же стадию — при лежащей базе такой круг сжёг бы бюджет Run
и закончился `budget_exhausted`. Повтор — `prifly project continue`, когда
зависимость вернулась.

Остальные узлы объявляют `impossible_verdicts: [blocked]`. Это не обещание за
исполнителя: их шаги на `step-result@1.0.0`, и `blocked` от них отвергает сам
контракт результата, называя его. Для прочих вердиктов `impossible_verdicts` по-
прежнему не объявляется: отчёт приходит от ассистируемого хоста, и утверждать за
него, чего он не вернёт, автор графа не может.

Вставка из `extend.yaml` в корень v6 отвечает за `blocked` так же: маршрутом или
`impossible_verdicts: [blocked]`; иначе `missing_handler … on/blocked`.

Внутри verify-once `pass` и `needs_revision` с gate ведут в выбор по blocking.
Его `rejected` требует gate: находки остались, нужен владелец или недоступна зависимость.
`fail/no_work` шага verify либо fix ведут в отдельный дочерний `no_work` без обязательного gate.

С classic `1.49.0` / profiled `1.50.0` корень обрабатывает этот `no_work` как `completed/rejected`.
Контракт корня не требует gate для rejected; он не публикует выходы на этом пути.
Continue повторяет verify целиком с сохранённым деревом. `partial` по-прежнему требует gate.
Имена дочерних outcomes не задают контракт корня: это разные уровни workflow.
Аналогичный остановленный путь review остаётся отдельной задачей.

## Версии ссылающихся компонентов

Шаг запечатывается вместе с байтами того, на что ссылается: его `instructions_ref`
и `context_refs` входят в его собственный документ по digest. Поэтому **поднимая
версию контекста или схемы, поднимайте версию каждого шага, который их называет,
и каждого workflow, который называет такой шаг.**

Иначе версия шага перестаёт быть его идентичностью: файл шага не менялся, а
байты под его версией — другие. В проекте на профиле `prifly-project-profile/3`
это незаметно, там версия компонента выводится из содержимого. В проекте на
`/2` — а это состояние живых установок — инвентарь авторитета закреплён ровно на
авторской версии, и обновление пакета отказывает `definition_drift`, называя шаг,
которого никто не трогал.

Отдельный Markdown в `context.source` тоже меняет bytes контекста. При его изменении
повышайте версию context, ссылающегося step и зависимых workflow.

`tests/test_versions.py` проверяет это правило и называет и ссылающийся файл, и
ссылку, чья версия ушла вперёд.

`tests/compiled_versions.py` дополнительно сравнивает собранные компоненты предыдущего выпуска и рабочего дерева.
Обе стороны используют один официальный бинарник, одинаковые stub skills и настройки по умолчанию.
Проверка читает ID, итоговую версию и SHA-256 каждого собранного документа.
Вид компонента (`kind`), ID и итоговая версия вместе задают его идентичность.
Одинаковые kind/ID/версия при разных отпечатках останавливают выпуск, включая разные hosts и package profiles.
Новая итоговая версия допустима, если компилятор назначил её при изменении зависимости.

```text
Предыдущий tag -> сборка -> ID + версия + SHA-256 --+
                                                 +-> проверка неизменности
Рабочее дерево -> сборка -> ID + версия + SHA-256 --+
```

Отдельный регрессионный сценарий меняет только инструкцию или схему, сохраняя YAML и авторскую версию шага.
На текущем Project profile `/3` компилятор должен назначить разные итоговые версии шага.
Отрицательные unit tests требуют отказа, если версия осталась прежней, а отпечаток изменился.
Проверка не заявляет приёмку исторических установок `/2` или миграцию уже отозванных пакетов.

## Проверки

Путь `RELEASED_PRIFLY` ниже должен указывать на официальный бинарник latest
stable из GitHub Releases; установленный локально бинарник может быть dev-сборкой.
Для проверки собранных версий нужен `PyYAML==6.0.1`, который также устанавливает CI.
[Готовый пример](examples/compiled-versions/README.md) содержит подготовку окружения, команды проверки и штатный вывод старой сборки.

```sh
python3 -B tests/test_versions.py
python3 -B tests/test_compiled_versions.py
python3 -B tests/compiled_versions.py --binary "$RELEASED_PRIFLY" --report /tmp/aif-compiled-versions.json
python3 -B tests/test_folders.py
python3 -B tools/derive_profiled.py --check
python3 -B tests/verify.py --binary "$RELEASED_PRIFLY"
python3 -B tests/compatibility.py --binary "$RELEASED_PRIFLY"
python3 -B tests/probes/feature_queue_check.py --binary "$RELEASED_PRIFLY" --report /tmp/aif-feature-queue-results.json
```

`tests/verify.py` ставит все восемь пакетов во временный Git-репозиторий,
создаёт stub skills и проверяет компиляцию, profiles, questionnaire, решения,
расширения и контракты workflow. `derive_profiled.py --check` только сверяет
производный пакет с classic. Эти проверки не вызывают LLM.

[Полный CI](.github/workflows/verify.yml) дополнительно проверяет W1/W2,
последовательную фичу, параллельное backend- и UI/UX-ревью, приёмку перед
интеграцией, cleanup и продолжение Runs. Browser cases используют настоящий
Chromium и детерминированные отчёты; живые LLM-наблюдения записаны отдельно
в [приёмке W5](docs/changes/qualify-parallel-implementation-review/feature-uiux-composition.md).

`tests/compatibility.py` идёт дальше: в одной authority он ведёт Classic по
Fast → Full → Ultra → default → Fast с собственным `extend.yaml` владельца и
разными байтами host skills, каждый вариант импортирует и запускает; затем один
раз запускает `aif-profiled` и читает, под какой версией состояния authority
запечатал Run с объявленным профилем и переводом (`core-state/35` и новее — на
0.13.41–0.13.44 такой Run уходил под контракт без этих полей). Каждый Run
доходит до выданного assisted handoff и там останавливается: живого AI-хоста
здесь нет, и всё, что за этой границей, проверкой не заявлено. Сеть,
AI Factory runtime и LLM не нужны ни одной проверке. GitHub Actions выполняет
то же самое после установки Pri-Fly официальным installer.

Отдельная [квалификация параллельного UI/UX](docs/changes/qualify-parallel-implementation-review/frontend-qualification.md)
проверяет browser contexts, тестовые identities, порты, cleanup и отмену на
Pri-Fly 0.13.77. Подключение к полному `aif-feature` описано в
[guide](docs/parallel-ui-ux.md); default остаётся последовательным. Общий стенд с native resource `limit: 1` для параллельной пары
не подходит, потому что лимит считает активные Attempts одного Run.

## Backlog

Перенесено из delivery roadmap Pri-Fly; ведётся здесь.

- Живой pilot `aif-classic` на реальной задаче в host session: провести один
  ограниченный Run и записать только наблюдаемый результат.
- Совместимость `aif-classic` с опубликованным AI Factory package: известен
  разрыв имён skills в released package; зафиксировать поддерживаемую версию
  upstream и обновить `decisions/INVENTORY.md`.
- `aif-fanout` остаётся compile-проверяемым полигоном: реальный выбор
  provider/model/reasoning появится только после
  `assisted-model-profile-protocol` в Pri-Fly.
