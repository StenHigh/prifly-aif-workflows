# Обновление Classic, Profiled и Fix до v1.58.0

Выпуск включает Classic и Profiled 3.2.0 и Fix 3.0.0.
Нужны официальный **Pri-Fly 0.13.90+**, Project profile `/3`–`/5` и checkout v1.58.0.
Core #22 добавил настройку предела. [Приёмка на 0.13.90](acceptance.md) относится к исходной реализации.
Эпик Classic использует 0.13.96. [Настройка и приёмка эпика](../classic-epic/release-guide.md)

## Новое поведение

Пакет объявляет `task_description_limit` в `compile-parameters.yaml`.
Проект выбирает значение в `.prifly/workflows/NAME/project/compile-values.yaml`:

```yaml
authoring: prifly-compile-values/1
values:
  task_description_limit: 32000
```

Без owner file используется 12 000 Unicode-символов.
Диапазон `1..9007199254740991` следует безопасному целочисленному представлению Core.
Бюджеты входного документа, runtime и модели действуют отдельно.
Число не разрешает произвольную замену схем или подмену ArtifactRef.

```text
новый Core -> новый package -> owner config -> prepare -> reviewed start
                   |              |
                   |              +-> update сохраняет owner bytes
                   +-> существующий Run сохраняет старые definitions/task
```

## Миграция

1. Установите официальный Pri-Fly 0.13.90+ и проверьте его версию.
2. Сохраните исходный пакет и конфигурацию активных или остановленных Run.
3. Обновите выбранный workflow до v1.58.0.
4. Создайте owner file с нужным пределом.
5. Переведите task consumers проекта на `{{schema_task}}`.
6. Выполните compile, prepare и reviewed start из [готового примера](../../../examples/task-description-limit/README.md).

Для обновления уже установленного workflow проверьте его origin.

```sh
PRIFLY_BIN=/absolute/path/to/prifly-v0.13.90
REPOSITORY=/absolute/path/to/project
"$PRIFLY_BIN" project workflows update aif-classic \
  --repository "$REPOSITORY" --ref v1.58.0
```

Для Profiled или Fix замените имя workflow. Возьмите contracts и tools из checkout v1.58.0.
Явная установка общих схем остаётся обязательной; native manifest composition-contracts1.2.0 и frozen1.0.0 не меняются.
Update сохраняет `extend.yaml` и `project/`; он не переводит старые project worker definitions на новый alias.
Не редактируйте upstream-owned `schemas/task.yaml` ради настройки проекта.

## Совместимость task

Classic/profiled/fix используют owned source `aif:schema/task@1.2.0` с параметром.
Compiler создаёт exact ref для выбранной сборки.
Внешний frozen task1.1.0 сохраняется для прежних public consumers и не получает эту настройку.
Смена схемы задачи означает новый major для всех трёх пакетов.

Project-owned consumers используют `{{schema_task}}` из своего source owner.
Положительный пример входит в native-приёмку; несовместимый frozen consumer получает отказ compilation.
W6 project-copy bundle3.0.0 использует этот alias. Старые copies требуют явного обновления по инструкции W6.
UI/UX, feature и остальные независимые shipping packages сохраняют свои bytes и контракты.

Прямой public Call `aif-ui-ux.review-for-change`2.0.0 принимает frozen task1.1.0.
Такой Call нельзя связать с owned task3.0.0 даже при одинаковом пределе 12 000.
Выберите один совместимый вариант до update:

1. Сохраните consumer2.0.0 из v1.57.0 для существующего public import и предела12 000.
2. Для Classic или Profiled из v1.58.0 установите [project-copy W6 bundle 3.0.0](../../../examples/review-uiux-extensions/README.md) с локальным `schema_task`.
3. Для standalone fix3.0.0 используйте его собственный graph. Task-aware public UI/UX2.0.0 в этот запуск не добавляйте.

## Continue

Для поддерживаемого остановленного Run сохраните исходный package source, profile и owner value.
Сначала выполните `project continue --prepare` с его реальным `--source-run`.
Несовместимая сборка получает отказ до нового Run и эффектов.
Для продолжения прежнего контракта нужны исходные package source, owner value и project consumers.
Возврат числа не переводит Run из2.0.0 в3.0.0. Восстановите совместимые исходники и получите новую сводку продолжения.
Новый start с другим пределом не изменяет старый Run и не мигрирует его.
После отмены writer требуется штатное разрешение его эффектов.

## Вывод старой сборки

После завершения зависимых Run выведите старую сборку командой `package remove`.
Сохраните исходники и owner configuration, если ещё нужен continue.
Возьмите точные ID и версию сборки из `package list`; не подставляйте авторскую версию пакета.
[Полные команды](../../../README.md#настройка-командой) различают удаление сборки и удаление установленной папки workflow.
Если пакет удерживает Run, сохраните пакет до разрешения зависимости.
`package revoke` оставьте для отзыва доверия: он блокирует старые pins и необратим.
Отзыв не служит штатным способом обновления или освобождения записей реестра.

## Каталог и выпуск

Центральный каталог закрепляет пакеты по тегу и точному коммиту.
При прямом обновлении передавайте `--ref v1.58.0`.
[Руководство выпуска](../../releases/v1.58.0.md) · [Официальный каталог](https://github.com/StenHigh/prifly-workflows)
