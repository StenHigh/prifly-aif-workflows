# Приёмка Classic с Go-тестами · 2026-12-14

Проверка [№36](https://github.com/StenHigh/prifly-aif-workflows/issues/36#issuecomment-7679365488) прошла на Linux amd64.
[Core 86e54bfa](https://github.com/StenHigh/prifly/commit/86e54bfac963aa64be2a0eb851b8c4b88a001a43) собран из Git-архива с Go 1.27.4.
SHA-256 бинарника — `6d5ff9de6bb1469489b9edf7fba4e11fd59cd707f1ff308cd4e00fa9f52a7c8e`.
[Журнал проверок](results.txt) содержит идентификаторы Run и ссылки на артефакты. Тестовая среда удалила временные проекты после экспорта.

## Что проверили

Реальный Core исполнял расширение Classic 3.8.1. Скрипт отвечал за хост и создавал Git-коммиты.
Исполнитель Core записывал результаты в порт `report`. Проверка экспортировала отчёты через `artifact export` и сверяла SHA-256.
Поддельный CLI имитировал Go-тесты на синтетических снимках. Обращений к Colab и платного расхода не было.

| Сценарий | Наблюдение |
| --- | --- |
| Потеря ответа после приёма | Один `execute`, один `recover`. После повторного `drive` тот же Run дошёл до `verify` с `passed → pass`. |
| Конкуренция за `heavy` | Первый Run держал ресурс на `verify`. Второй получил `heavy_busy` и `tests_failed → fail → rejected`. |
| Продолжение первого Run | После отказа `verify` план включил `tests` в `reused`. Новый Run начал с `verify`. Список вызовов CLI не изменился. |
| Потеря ответа и сверки | Повторный `drive` вернул `recovery_required`. Core сохранил `uncertain` при `phase: stopping`. Подтверждение `stopped` сохранило `recovered_test_report` и завершило Run с `failed` без вердикта. Второго `execute` не было. |
| Нет запрета перерасхода | При `no_paid_overage: false` Core ограничился `probe`. |
| Отказ до выделения сеанса | После `provider_declined` с нулевым резервом Core вернул `test_execution_unavailable`. При освобождении машины та же активация пошла локально. Неполный тестовый go.mod дал `local_failed → needs_revision`. |
| Сбой провайдера | `cloud_failed → needs_revision → rejected`. Шаг `verify` не запускался. |
| Неверный SHA | Проверка `head_commit` выдала `input_rejected`. После `probe` вызова `execute` не было. |

Отдельный локальный запуск исполнителя проверил настоящий `go-smoke` на архиве публичного коммита `86e54bfa`.
Прошёл `TestConciseWorkflowYAMLCompilesToTheSameRevision`. [Отчёт исполнителя](local-smoke.json) получен с тестовым конвертом вне Run.
Полный `go-test` на публичном снимке в этой приёмке не запускали.

На чистом проекте с профилем проекта `/3` проверили установку, компиляцию, подготовку и запуск до передачи хосту.
Проверки маршрутов использовали профиль проекта `/5`. Ответы содержали `project-start/12` и `core-read/47`.
[Схема пилота](https://github.com/StenHigh/prifly/blob/86e54bfac963aa64be2a0eb851b8c4b88a001a43/schemas/authoring/extension-test-offload-v1.schema.json) приняла расширение `/3`.
В этом Core вариант `/5` получает `project_extension_point_invalid` на `/resources/heavy` при подготовке.

На официальном Pri-Fly 0.13.116 проверили отказ от установки без изменения проекта.
Профили `fast`, `full`, `ultra` сохранили `implement → verify`.
Verify проверил 7 пакетов, 120 компонентов и 82 шага. Compatibility проверил 5 запусков и 4 сборки.

## Повторить проверку

Из корня этого репозитория задайте абсолютные пути. [Сборка Core и требования](README.md#1-подготовить-core-и-classic).
`STABLE` указывает на официальный бинарник 0.13.116. Проверка не требует профиля машины или учётной записи.

```bash
BIN=/absolute/path/to/prifly-86e54bfa
CORE=/absolute/path/to/pinned-core
STABLE=/absolute/path/to/prifly-0.13.116
python3 -B tests/fixture_environment.py python3 -B "$PWD/tests/probes/classic_go_tests.py" \
  --binary "$BIN" --core "$CORE" --stable "$STABLE"
python3 -B tests/verify.py --binary "$STABLE"
python3 -B tests/compatibility.py --binary "$STABLE"
```

Для отдельного сценария добавьте `--case recovery`, `--case uncertain`, `--case unavailable`, `--case negative` или `--case legacy`.
[Сценарии](../../tests/probes/classic_go_tests.py) используют [поддельный CLI](../../tests/probes/fake_go_provider.py).
В журнале список вызовов накапливается внутри каждого сценария.
