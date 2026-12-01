# AI Factory profiled workflow

Profiled 3.6.0 derives its review graph from Classic.
The [epic pilot](https://github.com/StenHigh/prifly-aif-workflows/tree/v1.60.0/examples/classic-epic)
opts in through its own Classic launch.

## Одно ревью исправленного коммита

На Pri-Fly 0.13.101 владелец выбирает дополнительное ревью после последнего принятого исправления.
Ревьюер использует профиль `careful-review` и читает точный SHA в исходном Run.
Чистый отчёт открывает `commit`. Публичный экспорт `review-commit` также доступен отдельно.
[Настройка и команды](../examples/review-limit/README.md).

## Project task limit

Use **Pri-Fly 0.13.101** and Project profile `/3`, `/4` or `/5`.
The package declares `task_description_limit` in `compile-parameters.yaml`.
The default is **12000 Unicode characters**. The allowed range is
`1..9007199254740991`, Core's safe JSON integer range. Other input/document
and host context budgets still apply independently.

Create `project/compile-values.yaml` inside the installed workflow folder:

```yaml
authoring: prifly-compile-values/1
values:
  task_description_limit: 32000
```

This file belongs to the project. Workflow update preserves it.
Compile, questionnaire prepare and reviewed start resolve it before task validation.
Changing the value requires a new launch review. Existing Runs keep their definitions.
For continue, preserve the source build and value; an incompatible build may refuse
before creating a Run. No saved Run migration is promised.

Task now uses the package-owned `aif:schema/task@1.2.0` source.
Project-owned consumers must use `{{schema_task}}` for the exact compiled type.
The former external `{{contract_schema_task}}` alias is removed from these packages.
Cross-owner consumers of the frozen task1.1.0 type require an explicit compatible design.
Profiled 3.6.0 uses [shared schemas 2.0.0](../contracts/README.md) from the same checkout.

[Complete setup, prepare/start, continue and opt-in example](https://github.com/StenHigh/prifly-aif-workflows/tree/v1.60.0/examples/task-description-limit).
The 2.0.0 section below records the previous release.


## Unified composition 2.0.0

Requires Pri-Fly >=0.13.86 and explicit installation of the
[pinned shared schema dependency](https://github.com/StenHigh/prifly-aif-workflows/blob/v1.57.0/contracts/README.md). New templates use
`prifly-extension/5`; folders use `/3`. Existing installed project files and
sealed Runs are never rewritten automatically. Review the migration before a
new Run. [Complete examples and native checks](https://github.com/StenHigh/prifly-aif-workflows/blob/v1.57.0/examples/unified-composition/README.md).


`aif-profiled` — это `aif-classic`, у которого **каждый шаг с моделью объявляет
профиль модели**, а `warmup`, `plan`, `implement` и второй читатель review
просят исполнять себя в отдельной сессии. Маршрут, мосты, схемы и каталог решений те же самые: папка не пишется
руками, её порождает `tools/derive_profiled.py` из `aif-classic`, и ворота
(`tests/test_folders.py`) отказывают, если она разошлась с тем, что пишет
инструмент. Починка моста в classic доезжает сюда перегенерацией. Единственный
файл, написанный руками, — этот README.

Хост, который ведёт заход, не меняется, и его модель тоже. Меняется то, что
шаг несёт в задаче (`session task`) поле `model_profile`, а хост обязан
ответить в отчёте одним из трёх: `honoured` с названной моделью,
`unavailable` (площадка не даёт выбирать) или `declined` с причиной. Молчание
— отказ `model_profile_unanswered`. Pri-Fly модель не выбирает и ответ не
проверяет; он его записывает (`attempts[].model_profile_report`) и считает.

Catalog installation copies this package folder only. Obtain the same
source checkout separately. Run its `tools/install_composition_contracts.py`
against the selected authority before compilation. The package installer does
not install this dependency or copy the repository tools automatically.

## Карта исходников

```text
workflow.yaml → warmup → plan → improve → implement → verify → security → review → commit
                                                   └─ verify-once/fix → повтор verify
```

| Что найти | Файл |
|---|---|
| Корневой маршрут, входы и переходы | [workflow.yaml](workflow.yaml) |
| Выключатель и лимит verify | [workflows/verify-batch.yaml](workflows/verify-batch.yaml) |
| Решение owner-only и fix | [workflows/verify-once.yaml](workflows/verify-once.yaml) |
| Порты verify и профиль модели | [steps/verify.yaml](steps/verify.yaml) |
| Полная инструкция verify | [instructions/aif-verify-bridge.md](instructions/aif-verify-bridge.md) |
| Подключение инструкции | [contexts/aif-verify-bridge.yaml](contexts/aif-verify-bridge.yaml) |
| Настройки проекта и переводы моделей | [extend.yaml](extend.yaml) |

Markdown source находится внутри profiled; установленный classic не требуется.
Готовые task, prepare/start/continue и обновление: [пример](../examples/classic/README.md).
Остальные инструкции и маршруты совпадают с classic с учётом объявленных выше model profiles.

С версии пакета `1.50.0` verify `fail/no_work` завершает Run как `completed/rejected` без обязательного gate.
То же правило действует для fix внутри verify. Корень не публикует выходы на этом пути.
Continue повторяет корневой verify целиком, сохраняя принятые стадии и рабочее дерево.
Готовый gate при `blocked` по-прежнему даёт `partial`; прежние отчёты остаются в истории.
Изменение получено штатным derive из classic `1.49.0`.

## Что объявляют шаги

| Шаг | `model_profile.requested` | Где исполняется |
|---|---|---|
| `warmup` | `fast-draft` | **своя сессия** — субагент или форк, только с `workspace/` задачи |
| `continue-improve`, `commit` | `fast-draft` | сессия хоста — модель хоста не сменить, ответ `unavailable` ожидаем |
| `plan`, `implement` | `deep-reasoning` | **своя сессия** |
| `review-challenge` | `independent-review` | **своя сессия**, по замыслу другая модель, чем у хоста |
| `improve`, `verify`, `security`, `review` | `careful-review` | сессия хоста |
| `fix` | `deep-reasoning` | сессия хоста |

Имена — требования к работе, не к продукту: `deep-reasoning` переживёт смену
площадки, `claude-opus-5` протухнет внутри запечатанного плана. Причина у
каждого профиля записана в самом шаге (`reason`).

## Перевод профиля в модель и effort

Перевод задаёт проект, а не движок и не пакет (Pri-Fly ≥ 0.13.43):

- **дефолты команды — в `extend.yaml`**, блок `model_profiles`, по хостам,
  известным движку (`claude-code`, `codex-cli`, `codex-app`). Шаблон пакета
  приезжает с ним; правьте под свою команду и коммитьте. Значения — слова
  самого хоста (`model`, `effort`, `reasoning_effort`…), движок их не читает;
- **переопределение разработчика — в `.prifly/local.yaml`**, вне репозитория:
  `prifly project local set --model-profile "claude-code deep-reasoning model=opus effort=high"`.
  Локальная запись **заменяет запись целиком**, ключи не сливаются.

При старте движок запечатывает перевод для хоста захода — правка `local.yaml`
на ходу идущий Run не меняет — и кладёт его в задачу шага рядом с профилем:

```json
{
  "model_profile": {"requested": "careful-review", "reason": "..."},
  "model_profile_translation": {"values": {"model": "opus", "effort": "medium"}, "source": "project_default"}
}
```

Раннер: перевод есть — стартовать сессию шага с ним и ответить `honoured` с
моделью, которую реально использовал; перевода нет — сделать шаг здесь и
ответить `unavailable`. Ответы копятся в `attempts[].model_profile_report`,
по ним и считается, исполняется ли объявленное.

Мосты `warmup`, `plan` и `implement` просят отдельную сессию прямо в тексте:
запустить её с профилем задачи, отдать ей только `workspace/` (пин, запечатанный
контекст, входы) и ничего из собственного контекста, отправить её отчёт без
правок. Основание — замер движка на живом заходе: `implement` в свежей сессии
шёл на ≈128K токенов контекста против 480–779K в длинной, без потерь на гейтах;
на первом заходе profiled (#151) `plan` 48 мин и `implement` 86 мин в субагенте
ответили `honoured`, а `fast-draft` в сессии хоста — `unavailable`, потому что
сессия модель не меняет: отсюда warmup в своей сессии. Гейты verify и review
остаются в сессии хоста; второй читатель (`review-challenge`) — в своей, и на
том же заходе выдумал 0 находок из 9 при настоящем блокере.

## Чем это отличается от classic для команды

Ничем в настройке, кроме блока `model_profiles`: тот же `extend.yaml`
(`profile`, `settings` для лимитов improve, `exclude`, `extensions`), те же
решения на старте, тот же граф. Хост, который не умеет запускать отдельные
сессии или выбирать модель, отвечает `unavailable` — это честная запись, а не
провал, и заход идёт как classic.

Что нужно измерить, прежде чем считать пакет выигрышем: одна и та же задача на
`aif-classic` и на `aif-profiled` — токены на шаг, минуты, блокеры на гейтах,
выдуманные находки, доля ответов `unavailable`. Второй пакет без этого замера
— вера, не экономия.

## Версии и идентичность

Компоненты, которых наложение не касается (схемы, решения, указатели на навыки,
нетронутые мосты), скопированы байт в байт и **сохраняют id** — одинаковые байты
под одним `id@version` для Pri-Fly один компонент, так `aif-fanout` уже делит
`aif:context/aif-improve` с classic. Всё, что наложение меняет (шаги, мосты
warmup/plan/implement, воркфлоу, корень), живёт в пространстве имён `aif-profiled:`
(`aif-profiled:step/verify`) и с собственными версиями: они рождаются равными
версиям источника, дальше растут сами — инструмент поднимает minor, когда
байты разошлись с закоммиченными или сдвинулся названный компонент.
`tests/test_versions.py` проверяет, что правило применено.

Нужен Pri-Fly не ниже `0.13.43`: `model_profile` (StepDefinition v9, 0.13.41),
materialise-only дерево на шаге v9 (0.13.42), `model_profiles` в `extend.yaml`
и `model_profile_translation` в задаче (0.13.43). С `v1.45.0` — не ниже
`0.13.53`: гейты возвращают `blocked`, и шаг гейта с профилем поднимается до
StepDefinition v10 (подробности — в корневом README, «Вердикты»).
