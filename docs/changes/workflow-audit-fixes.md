# Исправления после архитектурного ревью v1.58.0

База проверки — выпущенный коммит `80ddab3`. Графы и входы проверяются
на выпущенном Pri-Fly `0.13.96`. Минимальная версия для обычных Classic,
Profiled, Fix и установки W6 остаётся `0.13.90`. Epic требует `0.13.96`.

## Поведение

- Classic, Profiled и Epic завершают ревью штатным `rejected` при `no_work`.
  Подготовка продолжения возвращает стадию `review`. Улучшение плана обрабатывает
  тот же исход в своём повторе. Fanout завершает Run с `rejected` без плана.
- Инструкции ревью требуют gate для `needs_revision`. Если оценки нет,
  исполнитель возвращает `no_work` без gate. Новый gate `1.3.0` проверяет
  зависимость флагов. Fix проверяет typed outcome `planned` перед исполнением.
- W6 сохраняет формат существующего расширения. Preview проверяет совместимость
  scoped points до записи. Повтор слияния эпика с открытым MR требует явного
  `--retry-pending`. Скрипт заново проверяет SHA, review gate и pipeline.
- Review Evidence и Test Audit ограничивают краткий gate. Полные данные
  остаются в запечатанном отчёте. UI/UX хранит полный текст и сценарии в
  конфигурации и использует дайджест, когда встроенный контекст превышает лимит.
  Конфигурация допускает до 40 сценариев на применимую проверку.
- Проверки исходных версий и собранных компонентов используют общий поиск
  предыдущего стабильного релиза. Ручные пробы требуют новый рабочий каталог.

Точное разрешение runtime-решения из условия графа остаётся задачей Core.
Движок хранит ответ, а текущее условие Fix читает его копию в артефакте шага.
[Диагностика исходов Core](https://github.com/StenHigh/prifly/issues/30) ·
[Доступ условия к сохранённому решению](https://github.com/StenHigh/prifly/issues/31)

## Подготовленные версии

| Запись каталога | Версия пакета |
| --- | --- |
| Classic, Profiled | 3.3.0 |
| Fix | 3.1.0 |
| Fanout | 1.6.0 |
| Feature | 1.5.0 |
| Review Evidence | 1.2.0 |
| UI/UX | 2.1.0 |
| OpenClaw Test Audit | 1.2.0 |

Проектный Epic имеет версию `1.2.0`, W6 bundle — `3.1.0`. Опубликованный
каталог по-прежнему закрепляет релиз `v1.58.0`. Версии из таблицы относятся
к исходникам этой ветки.

## Подготовка и проверки

`SOURCE` — абсолютный путь к checkout с исправлениями. `BIN` — абсолютный
путь к выпущенному бинарю Pri-Fly. Пробы сами создают временные проекты.

```bash
SOURCE=/absolute/path/to/aif-workflows
BIN=/absolute/path/to/prifly-v0.13.96
cd "$SOURCE"
python3 -B tests/verify.py --binary "$BIN"
python3 -B tests/compatibility.py --binary "$BIN"
python3 -B tests/compiled_versions.py --binary "$BIN" --baseline v1.58.0
python3 -B tests/probes/audit_outcomes.py --binary "$BIN" --package epic-classic --case review
python3 -B tests/probes/audit_outcomes.py --binary "$BIN" --package aif-fanout --case fanout
python3 -B tests/probes/audit_w6_overlay.py --binary "$BIN"
python3 -B tests/probes/evidence_check.py --binary "$BIN" --case long-finding
python3 -B tests/probes/test_audit_check.py --binary "$BIN" --case long-finding
python3 -B tests/probes/product_check.py --binary "$BIN" --case long-description
```

Для существующей authority явно установите новые схемы перед compile или start.
`AUTHORITY` — абсолютный путь к каталогу состояния проекта.

```bash
AUTHORITY=/absolute/path/to/prifly-state
python3 "$SOURCE/tools/install_composition_contracts.py" --binary "$BIN" --project "$AUTHORITY"
```

[Самостоятельный Classic, Profiled и Fix](../../examples/task-description-limit/README.md) ·
[Подключение Epic и запуск задач](../../examples/classic-epic/README.md) ·
[Подключение W6 и preview](../../examples/review-uiux-extensions/README.md)

Для Classic или Profiled подставьте абсолютный путь checkout проекта в
`PROJECT`, имя запуска в `LAUNCH` и ID остановившегося Run в `RUN`.
Сначала просмотрите структуру `recovery` и `review_digest`.

```bash
"$BIN" --project "$AUTHORITY" --json project continue --repository "$PROJECT" \
  --launch "$LAUNCH" --host codex-cli --source-run "$RUN" --prepare
"$BIN" --project "$AUTHORITY" --json project continue --repository "$PROJECT" \
  --launch "$LAUNCH" --host codex-cli --source-run "$RUN" --expected-launch-digest "$DIGEST"
```

`DIGEST` — значение `review_digest` из проверенной сводки. Для ожидания
следующей серии Epic оставьте хост на исходном Run. Старые полностью
собранные пакеты и контракты сохраняют прежние артефакты.

## Результаты приёмки

Verify и Compatibility прошли на Pri-Fly `0.13.96`. Матрица сравнила
42 сборки v1.58.0 и 42 сборки исправленного дерева. В 3708 компонентах
не оказалось совпадений идентичности с разными байтами.

На Pri-Fly `0.13.90` W6 сохранил две существующие точки, а Core отклонил
противоречивый gate. На `0.13.96` оба поколения Classic собраны в одной
authority после явной установки нового контракта. Тесты GitLab используют
локальный адаптер и проверяют повтор до и после подтверждения слияния.
