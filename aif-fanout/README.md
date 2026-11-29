# AI Factory fan-out workflow

Fanout 2.0.0 использует формат папки `/3`, расширения `/5` и WorkflowRevision v8.
Проверенная версия Pri-Fly — `0.13.98`. Если выбор или применение останавливается,
Fanout завершает Run с `rejected` без плана.

Этот optional package дорабатывает существующий plan одним parallel pass:
независимые ракурсы `coverage` и `risk` → выбор разработчика → применение
принятых предложений. Он намеренно отделён от `aif-classic`.

Названия `coverage` и `risk` задают ракурсы ревью. Host сам выбирает модель.

## Карта файлов

Сначала прочитайте `workflow.yaml`, затем `workflows/improve-pass.yaml`.
Root передаёт JSON plan одному проходу. Improve-pass запускает coverage/risk и ждёт обе ветви.
`workflows/improve-branch.yaml` вызывает `steps/improve.yaml` для каждого ракурса.
Join возвращает исходный plan при succeeded. Иначе choose/apply обрабатывают предложения.
`steps/choose.yaml` закрепляет выбор; `steps/apply.yaml` возвращает новый plan.
`contexts/select.yaml` короткий, поэтому инструкция остаётся рядом с metadata.
`contexts/aif-improve.yaml` закрепляет внешний host skill, без копирования его текста.
Схемы и короткие scalar ports сохранены: их связи видны без раскрытия.

```text
workflow → improve-pass → [coverage | risk] → join → done
                                              └─ choose → apply → changed
```

[Готовый JSON-план и команды запуска](../examples/fanout-fix/README.md).
