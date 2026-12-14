# Примеры workflow

[Переход существующего проекта](../docs/upgrade-workflows.md) показывает, как перенести настройки к этим примерам.

[Проверки после архитектурного ревью](../docs/changes/workflow-audit-fixes.md)
показывают нативные сценарии для новых границ и продолжения.

| Задача | Пример | Что нужно настроить |
| --- | --- | --- |
| Проверить версии перед выпуском и вывести старую сборку | [Compiled versions](compiled-versions/README.md) | Pri-Fly 0.13.116, полный checkout и PyYAML; сравнение compiled ID/version/SHA-256 и отдельный `package remove`. |
| Настроить предел длинного task | [Task description limit](task-description-limit/README.md) | Classic или Fix из v1.63.0, Pri-Fly 0.13.116 и проектная настройка. |
| Пройти полный цикл разработки | [Самостоятельный Classic](task-description-limit/README.md) | Task, AI Factory skills, project checks; prepare/start/continue и отдельное opt-in review/UI/UX. |
| Проверить исправленный коммит после лимита ревью | [Одно ревью точного коммита](review-limit/README.md) | Classic 3.8.1, Pri-Fly 0.13.116. Решение в исходном Run и самостоятельный запуск. |
| Проверить публичный коммит Core до verify | [Classic с Go-тестами](classic-go-tests/README.md) | Отдельный запуск, Core с `test_offload_admission`, утверждённый снимок и запрет платного перерасхода. |
| Запустить эпик Classic | [Classic с Codex и GitLab](classic-epic/README.md) | Pri-Fly 0.13.98, отдельный запуск, тестовый проект GitLab и чаты Codex. |
| Проверить качество изменённых тестов | [OpenClaw test audit](test-audit/README.md) | Исходная база, patterns для Python/Node/monorepo; preview/start/continue. AI Factory skills не нужны. |
| Вставить аудит тестов в свой маршрут | [Test audit через extend.yaml](test-audit-extension/README.md) | Собственный package/launch, producer typed request и evaluate; opt-in. |
| Проверить текущую реализацию внутри своего workflow | [Review/UI/UX через native call в extend](review-uiux-extensions/README.md) | Три opt-in режима, project bundle, критерии и собственная браузерная среда; classic upstream сохраняется. |
| Подключить публичный UI/UX к Fix | [Native Call в `before-quality`](fix-uiux/README.md) | Выпуск v1.60.0, один типизированный шаг и полный текст задачи. |
| Реализовать небольшую фичу | [Small feature](small-feature/README.md) | Task и критерии checks/security/review; frontend environment при необходимости. |
| Взять небольшую фичу из очереди | [Native queue → aif-feature](native-queue/README.md) | Отдельные queue TaskInput и typed feature input; prepare/start/continue, история Runs и явное complete. Есть изолированная CLI-проверка. |
| Проверить объединённый результат | [Verified integration](verified-integration/README.md) | Точные source/target commits, команды приёмки, явно выбранный режим интеграции. |

Каждый пример указывает опубликованный tag или проверенный source commit.
Для текущих пакетов используйте v1.63.0. Адаптируйте данные
под проект и просмотрите сводку prepare. Передайте её digest в start.

- [Самостоятельные fanout/fix](fanout-fix/README.md): JSON-входы, preview/start и поддерживаемый fix continue.

- [Самостоятельные review/UI/UX](review-ui-ux/README.md): request/configuration, preview/start/continue и отдельный opt-in.

## Unified composition `/5` — v1.57.0

[Public imports и scoped points](unified-composition/README.md) показывают
public UI/UX2.0.0 и собственный consumer на выпущенном Core0.13.90. Общие схемы требуют
явной установки. Пример task-aware Call содержит task, implementation,
applicability и optional configuration. UI/UX2.0.0 опубликован в v1.57.0;
общая зависимость устанавливается отдельно из точного checkout.

## Проектный предел task.description

[Task description limit](task-description-limit/README.md) даёт owner config32000, Unicode task16557,
полные команды install/compile/prepare/start и поддерживаемый continue для пакетов v1.63.0 на Pri-Fly 0.13.116.
Opt-in project consumers подключаются отдельно через schema_task.
