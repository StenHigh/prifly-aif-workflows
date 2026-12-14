# CONTEXT_STATE

Рабочее состояние репозитория пакетов AI Factory для следующей сессии.
Нормативная правда — в самих YAML, declared worker scripts и в `aif-classic/decisions/INVENTORY.md`;
этот файл только ориентирует. История до 2026-09-25 (заходы пилота, выпуски
движка 0.10–0.13.54, переход на AI Factory 2.19.0, WorkflowRevision v4) —
в git: `git show d388b92:CONTEXT_STATE.md` (2330 строк, оглавление — `mdq tree`).

## v1.63.0 · Go-тесты для Classic · 2026-12-14

[Выпуск](docs/releases/v1.63.0.md) включает пример `classic-go-tests` из [PR №37](https://github.com/StenHigh/prifly-aif-workflows/pull/37).
Семь пакетов и `composition-contracts@2.0.0` совпадают с v1.62.0. Каталог указывает на `d86723c`.
Ворота выверены против выпущенного Pri-Fly `v0.13.116`. Пилот проверен на Core `86e54bfa` с поддельным провайдером.

## №36 · отдельный запуск classic-go-tests · 2026-12-14

Ворота выверены против выпущенного Pri-Fly `v0.13.116`. SHA-256 архива Linux amd64 совпал с манифестом.
Verify проверил 7 пакетов, 120 компонентов и 82 шага. Compatibility выполнил 5 запусков на 4 сборках.
После 0.13.107 Core проверяет маршруты дочерних workflow до запуска, восстанавливает решения и отслеживает продолжения задач Epic.
Изменились изоляция рабочих копий Codex и монитор. Базовые пакеты совместимы. Дополнительные функции Epic оставили за рамками пилота.

[Пример №36](examples/classic-go-tests/README.md) наследует Classic 3.8.1. Обычные профили и версии опубликованных пакетов сохранены.
Пилот требует `test_offload_admission`. На Core `86e54bfa` используйте расширение `/3` для корневого шага. Валидатор `/5` отклоняет поле `offload_stages`.
[Приёмка](examples/classic-go-tests/acceptance.md) проверила поддельный CPU-провайдер, сверку и продолжение без повторной отправки.
Установщик читает `packages.aif-classic.source` и сохраняет лимиты `heavy` из слоёв выбранного Classic.
Сценарий `relocated` проверяет перенос каталога на Core `86e54bfa`. В CI добавлены автономные тесты установщика.
Публикуйте профиль машины после утверждения снимка. Core сохраняет первый SHA для текущей активации.
Локальный go-smoke прошёл на `86e54bfa`. Реальный Colab не запускали. Платный перерасход запрещён.

## Проверка набора v1.62.0 на Pri-Fly v0.13.107

Ворота выверены против выпущенного Pri-Fly `v0.13.107` на Linux x86_64. Verify проверил 7 пакетов, 120 компонентов и 82 шага. Compatibility выполнил 5 запусков на 4 разных сборках. SHA-256 бинарника — `0f585ad42b1ce178b470acdabbfc7d241f561323e44c752977605bce4db23e81`. [Выпуск Core](https://github.com/StenHigh/prifly/releases/tag/v0.13.107)

Core обновил инструкции хоста, распознавание предыдущей версии сгенерированного `prifly-run` и примеры запуска задач эпика. Пакеты набора совместимы с этим выпуском без изменений. [Изменения Core](https://github.com/StenHigh/prifly/compare/v0.13.106...v0.13.107)

На 0.13.107 прошли все 17 параллельных браузерных сценариев. На 0.13.106 и 0.13.107 сценарий `intervening-edit` сохранил правку владельца, заблокировал устаревшие отчёты и вернул ожидаемый `partial`.

## v1.62.0 · повторное ревью по решению владельца

Ворота выверены против выпущенного Pri-Fly `v0.13.106`. В наборе семь workflow. После v1.61.0 изменился пакет `aif-classic`, с 3.6.0 до 3.8.1. Общие схемы поставляются как `composition-contracts@2.0.0`.
При лимите автоматических раундов 3 владелец разрешил 17 ревью 17 разных исправлений в одном Run. Восемнадцатым ответом он остановил Run. [Выпуск и команды установки](docs/releases/v1.62.0.md) · [Приёмка №24](https://github.com/StenHigh/prifly-aif-workflows/issues/24#issuecomment-7343786561)
Матрица выпуска собрала по 33 конфигурации v1.61.0 и v1.62.0. Она сверила 3 015 компонентов и 681 уникальную идентичность. Verify прочитал 120 компонентов и 82 шага. Compatibility проверил 5 запусков на 4 разных сборках.

## Проверка Classic 3.8.1 на Pri-Fly 0.13.106

Ворота выверены против выпущенного Pri-Fly `v0.13.106`. SHA-256 бинарника Linux amd64 — `334379397064afcd5f9653c2b8ee3d93eb8ba3384bcc117730eacff62c3f517f`. Verify проверил 7 пакетов, 120 компонентов и 82 шага. Compatibility выполнил 5 запусков на 4 разных сборках. [Выпуск Core](https://github.com/StenHigh/prifly/releases/tag/v0.13.106)

Core добавил отдельную операцию вывода старых Run из хранения с предварительным просмотром и подтверждением владельца. Пакеты продолжают использовать прежний контракт запуска. После обновления с 0.13.105 завершённый Run сохранил состояние и все 178 событий. Новый Run открыл свой вопрос.

На 0.13.106 девять согласий дали девять ревью в одном Run. Новый процесс хоста восстановил ожидающий вопрос. Full принял согласие и остановку по одному разу. Приёмка №24 также покрыла стандартный лимит 3 и 17 последовательных согласий на 0.13.105. [Результаты, версии и Run ID](https://github.com/StenHigh/prifly-aif-workflows/issues/24#issuecomment-7343786561)

## Classic 3.8.1 · повторная доставка ответа владельца

Ворота выверены против выпущенного Pri-Fly `v0.13.105`. SHA-256 бинарника Linux amd64 — `fcc05384454f99c957b2578f6c4f21300e53246d5f1b213c252fa1c8e3919855`. Verify проверил 7 пакетов, 120 компонентов и 82 шага. Compatibility выполнил 5 запусков на 4 разных сборках. [Выпуск Core](https://github.com/StenHigh/prifly/releases/tag/v0.13.105)

В `v0.13.104` Full обновил показ стадий и состояния Run. В `v0.13.105` появились история Run и вложения. Core также читает отчёт для условия перехода при первой остановке из записи решения владельца. Classic использует исходный контракт `owner_attempt` из `v0.13.103`. [Исправление Core](https://github.com/StenHigh/prifly/pull/57)

При автоматическом лимите 1 девять отдельных согласий дали девять ревью в одном Run. При лимите 8 после двух согласий чистое ревью открыло `commit`. Тест сопоставляет все попытки ревью с решениями владельца, включая одновременную и повторную доставку ответа.
Форма Full указывает, как прочитать сводку исправления и сравнение замечаний. Приёмка проверила перезапуск Full и историю завершённого Run. [Результаты и сценарии](docs/releases/review-limit.md)

## Classic 3.8.0 · разрешение на одно дополнительное ревью

Ворота выверены против выпущенного Pri-Fly `v0.13.103`. SHA-256 бинарника Linux amd64 — `20e889243243c53e295a94edc20cae2d55949648af468543340425ea561f5f2f`. [Выпуск Core](https://github.com/StenHigh/prifly/releases/tag/v0.13.103).

Обычный Classic использует `owner_attempt` из WorkflowRevision 10. Каждое согласие открывает одно ревью SHA последнего принятого исправления. После следующего исправления Core запрашивает отдельное решение.
На официальном бинарнике проверены 7 пакетов, 120 компонентов и 82 шага. Проверка совместимости выполнила 5 запусков на 4 разных сборках.

## Classic 3.7.0 · повторное ревью принятого исправления

После блокирующего ревью Classic передаёт замечания в исправление. Новый вопрос, повторное ревью и шаг `commit` используют SHA принятого исправления. Сценарий `repair-clean` проверяет этот маршрут на стабильном Core 0.13.102.

## v1.61.0 · снятие aif-profiled · 2026-12-01

Ворота выверены против выпущенного Pri-Fly `v0.13.102`. SHA-256 бинаря Linux amd64 — `43ac5625d28476bfcc5181f257aa589297b875783bb0c1ae5b5a5f54c8025630`.
Core обновил мобильное представление Full и изоляцию тестов. Эти изменения совместимы с семью поставляемыми workflow. [Выпуск Core](https://github.com/StenHigh/prifly/releases/tag/v0.13.102).

Полный цикл разработки выполняет Classic 3.6.0. Из поставки удалены Profiled, генератор его папки и запись каталога.
Для уже установленного Profiled сохраните исходный launch. Последний опубликованный пакет 3.4.0 доступен по тегу v1.60.0. [Состав и переход](docs/releases/v1.61.0.md).
Verify собрал семь пакетов и прочитал 122 компонента и 82 шага. Генератор подтвердил все 17 схем и манифест `composition-contracts@2.0.0`.
Проверка версий собирает пакеты из каждого выпуска по его собственным манифестам. Она учитывает компоненты снятого пакета при сравнении с v1.60.0.

Восьмой блокирующий отчёт Classic пока завершает Run с `partial`. Для следующего явного согласия требуется изменение Core. [№24](https://github.com/StenHigh/prifly-aif-workflows/issues/24) · [Core №49](https://github.com/StenHigh/prifly/issues/49).

## №24 · решение владельца в исходном Run · 2026-12-01

Ворота выверены против выпущенного Pri-Fly `v0.13.101`. Обе подписи манифеста и SHA-256 архива Linux amd64 проверены. SHA-256 бинаря — `fb98dc4532453768e21708ab351a06ab3717ba697af5c487f6cc0f34f239a50f`.
В 0.13.100 Full получил переход к открытому вопросу и причину окончания ветви. В 0.13.101 WorkflowRevision 9 читает записанное решение конкретной попытки в условии выбора. [Core №40](https://github.com/StenHigh/prifly/issues/40) · [Core №31](https://github.com/StenHigh/prifly/issues/31) · [PR Core №46](https://github.com/StenHigh/prifly/pull/46).

Classic и Profiled 3.6.0 используют это условие после последнего принятого исправления в обычной ветви review. Единственное согласие открывает одно ревью исправленного SHA. При новом препятствии владелец получает свежий отчёт и новый запрос. Core требует конечного предела повтора. Пакет допускает восемь отдельных согласий для одного исправления.
Для отдельного `review-commit` по-прежнему доступен захват патча. Оба маршрута используют один граф проверки SHA и свежего отчёта. [Пример запуска и ответа](examples/review-limit/README.md) · [Руководство кандидата](docs/releases/review-limit.md).

На 0.13.101 исходный `main@d24438f` прошёл verify и compatibility. Новый регрессионный тест воспроизвёл прежний `partial` до появления вопроса.
В кандидате Chromium открыл один и тот же запрос до и после перезапуска Full. Первая отправка через форму вернула HTTP 200, повтор тех же данных — HTTP 409. После повторной доставки через CLI остались одна запись ответа, одна попытка ревью и успешные `commit` и `done`.
При повторном замечании тест вернул владельцу свежий отчёт. Просроченный ответ на первый запрос сохранил второй в ожидании. Явная остановка вернула последний `gate` и отдельный результат `stop_reason` «Остановил владелец». При `pass` без записи решения граф выбрал `on_unknown`.
Для завершённого Run Classic 3.5.0 версия состояния и 141 событие совпали до и после установки кандидата. Новый Run в том же проекте дошёл до нового вопроса. Проверенный `project continue` после остановки владельцем создал новый Run без сохранённого согласия. Прикладные ответы были сценарными.

Verify проверил 8 пакетов, 152 компонента и 98 шагов. Compatibility проверил 5 запусков и 4 сборки. Матрица из 42 сборок v1.60.0 и 42 сборок кандидата проверила 3942 компонента и 990 идентичностей.
В изолированном проекте без общих схем компиляция остановилась до создания Run. После установки `composition-contracts@2.0.0` в тот же каталог состояния разрешились `gate-result@1.3.0` и сборка Classic. Все 17 общих схем, манифест и lock побайтно совпадают с v1.60.0. [Установщик и контракт](contracts/README.md).

## №24 · данные вопроса и одно ревью исправленного коммита · 2026-11-30

Ворота выверены против выпущенного Pri-Fly `v0.13.99`. SHA-256 официального бинаря Linux amd64 — `9f7d4c4222d312168239197d52cdf21fda7a2d109fa9649fcf334c56df6f276c`.
Core добавил персональные представления Full и уведомления Android. Контракты пакетов для этого выпуска прежние.
База кандидата Classic и Profiled 3.5.0 — `main@8f929e3` (v1.60.0). [Руководство кандидата](docs/releases/review-limit.md).

`tools/review_limit.py` читает из исходного Run последний принятый fix и предыдущий отчёт той же итерации.
Публичный `review-commit` один раз проверяет записанный SHA и возвращает свежий отчёт.
Обычный Classic на границе лимита пока завершает Run с `partial`. Подключение ответа владельца ждёт стабильного Core с поддержкой №31.
[Задача пакетов №24](https://github.com/StenHigh/prifly-aif-workflows/issues/24) · [Core №31](https://github.com/StenHigh/prifly/issues/31) · [Готовый пример](examples/review-limit/README.md).

На 0.13.99 тесты воспроизвели границу одного и двух раундов. Недоступная проверка без принятого fix завершилась со своей причиной.
Отдельные Run проверили чистый отчёт, повторный блокер, недоступную проверку, подменённый и отсутствующий SHA. Через Profiled прошёл вызов с профилем `careful-review`.
Патч сохранил байты при смене `HEAD`, индекса и локальных атрибутов Git. Команды примера передали исправление из завершённого Run на отдельное ревью и дошли до `succeeded`.
При воспроизведении неполной истории утилита указала причину недоступного сравнения. Ответы ревьюера были сценарными.
Verify собрал 8 пакетов, прочитал 144 компонента и 94 шага. Compatibility проверил 5 запусков и 4 сборки.
Матрица из 42 сборок v1.60.0 и 42 сборок кандидата проверила 3798 компонентов и 942 идентичности.
Генератор выбирает общие схемы по ссылкам `contract_schema_*`. Все 17 схем, манифест и lock пакета `composition-contracts@2.0.0` побайтно совпали с v1.60.0.

## Выпуск v1.60.0 · 2026-11-30

Ворота выверены против выпущенного Pri-Fly `v0.13.98`. Более новых стабильных версий перед подготовкой не было.
[PR №23](https://github.com/StenHigh/prifly-aif-workflows/pull/23) влит в main коммитом `49b2f6c`. [Все шесть заданий CI PR](https://github.com/StenHigh/prifly-aif-workflows/actions/runs/46309187300) прошли.
[Руководство выпуска](docs/releases/modern-workflow-contracts.md) описывает версии, установку и отдельный opt-in. [Руководство перехода](docs/upgrade-workflows.md) показывает обновление с сохранением проектных настроек.

## Модернизация — форматы оставшихся пакетов · 2026-11-29

Ворота verify/compatibility выверены против выпущенного Pri-Fly `v0.13.98`. Новых выпусков нет.
Feature, Fanout, Review Evidence и OpenClaw Test Audit 2.0.0 используют папки `/3`, расширения `/5` и WorkflowRevision v8 для корневых и дочерних графов.
Fanout использует policy `local@4.0.0` и схему результатов assisted-шагов `step-result@2.0.0`. Отдельные Run вернули исходный план, применили выбранное предложение и проверили остановки `no_work` и `blocked`.
W6 3.3.0 принимает формат папки `/3` и расширения `/5`. Установщик больше не повышает старые форматы и сохраняет байты профиля проекта.
В проверках Feature и Review Evidence продолжение относится к Run текущей версии.

Из коммита `a6b03b5` каждый из четырёх пакетов установлен побайтно в отдельный Git-проект с пустым хранилищем. Все прошли `compile` с суффиксом `b2`, `prepare` (`project-launch-summary/7`) и `start`.
Проверены четыре Feature overlay, JSON-план Fanout, готовый request Review Evidence и три шаблона Audit. Старые пакеты схем для этих запусков не устанавливались.
Feature backend, frontend и параллельный backend завершились успешно. Review Evidence и Test Audit прошли свежие запуски и reviewed continue. Прикладные ответы сценарные.
Параллельные UI и UX Feature также прошли в Chromium ревизии 1248. Стенд использовал Playwright 1.64.1 и сценарные ответы.
Три сценария очереди Feature прошли на сводке `/7`: backend, blocked-resume и cancel-resume.
Verify: 8 пакетов, 138 компонентов, 90 шагов. Compatibility: 5 запусков и 4 сборки текущих профилей. W6: 18 сборок и 8 ожидаемых отказов.
Релизная матрица 42+42 проверила 3708 компонентов и 1236 идентичностей.
Проверены новые примеры и локальный каталог. [Руководство кандидата](docs/releases/modern-workflow-contracts.md).

[Переход существующего проекта](docs/upgrade-workflows.md) проверен на Pri-Fly `0.13.98` в отдельных Git-проектах.
Схемы 2.0.0 конфликтуют с установленными схемами 1.x по идентификатору компонента. Клон с прежним профилем и новым каталогом состояния устраняет конфликт.
Обновление с v1.59.0 сохранило байты проектных расширений и файлов, собрало восемь пакетов и запустило новый Fix по проверенной сводке.
Перенос прямого вызова UI/UX с v1.57.0 завершил Fix. Публичный UI/UX получил те же байты задачи с 16 557 символами описания. Ответы были сценарными.
Отдельная чистая установка с тестового профиля `/2` собрала Fix и запустила новый Run.
Без старых схем четыре самостоятельных пакета обновились в текущем каталоге состояния. Все собрались, Fanout запустился по проверенной сводке.

## Модернизация — первый этап · 2026-11-29

Ворота verify/compatibility выверены против выпущенного Pri-Fly `v0.13.98`.
0.13.97 уточняет authoring, map, бюджет вложенности и защиту файлов проекта.
0.13.98 добавляет связь мониторинга Run с чатами и ответами Epic.
Дополнительных правок для этих версий не потребовалось. SHA-256 бинаря
`54a7480a5b6937b4f1739a1dd53e2abd6ac6d7bb5048463598ae595b70520862`.
Verify: 8 пакетов, 138 компонентов, 90 шагов. Compatibility: 5 запусков, 4 сборки, 5 доверенных пакетов.
Матрица 42+42 сборки с v1.59.0 проверила 3708 компонентов и 999 точных идентичностей.
W6: 18 сборок и 8 ожидаемых отказов. Combined на минимальном consumer дошёл до commit.
Готовые входы Classic, Profiled и Fix прошли prepare/start.

Ветка `codex/modern-workflow-contracts` основана на `c6a9724`.
`composition-contracts@2.0.0` включает 17 актуальных схем в одном bundle без зависимостей.
16 опубликованных схем сохранили точные байты. Устаревшие пакеты схем исключены из установки кандидата.
Classic и Profiled 3.4.0, Fix 3.2.0 и UI/UX 3.0.0 используют этот bundle.
Публичный `review-for-change` принимает `review-task`. Пример Fix добавляет один шаг и вызывает публичный UI/UX через `/5`.
Шаг сохраняет исходный SHA-256 задачи после привязки к общему типу. Предел Fix остаётся настраиваемым.
Сценарии с 23 и 16 557 символами прошли compile, prepare, start и дошли до успешного commit.
Проверка сопоставила полные байты задачи, отчёт и ссылку на исходный отчёт.
Передача схемы Fix напрямую получила `port_type_mismatch`. Сценарий `unknown` остановил Run.
Reviewed continue повторил `quality` и довёл `required` до запроса среды с исходным SHA-256 задачи.
Установка Fix и UI/UX из коммита `191414c` создала точные копии папок и импортировала только схемы 2.0.0.
Проба использует сценарные ответы без модели и браузера. Команды установки находятся в `examples/fix-uiux/README.md`.
Это кандидат без нового тега.

## Выпуск v1.59.0 · 2026-11-29

Ворота verify/compatibility выверены против выпущенного Pri-Fly `v0.13.96`.
Перед подготовкой latest stable сверён. Новых выпусков нет.
PR #21 влит в main `fe77b10`. [CI merge-коммита](https://github.com/StenHigh/prifly-aif-workflows/actions/runs/46262951795).
Обновлены восемь пакетов и общий пакет схем `composition-contracts@1.3.0`.
Инструкции установки, обновления и запуска — в `docs/releases/v1.59.0.md`.

## Исправления после архитектурного ревью v1.58.0

Ворота выверены против выпущенного Pri-Fly `v0.13.96`. Стабильных
выпусков новее нет. Нативные проверки W6 и условного gate прошли также на
`v0.13.90`. Предыдущий выпуск пакетов — `v1.58.0`.

Исправлены маршруты `no_work`, несовпадающие инструкции, условие `planned`,
формат существующего расширения W6, переполнение краткого gate, проекция
UI/UX, предел числа наблюдений, повтор GitLab PUT, выбор базы проверок версий
и резервирование рабочих каталогов проб. Полные отчёты сохраняют исходный
текст. Схемы 1.0.0 и 1.2.0 устанавливаются с прежними байтами вместе с
composition-contracts 1.3.0. Обе версии Classic компилируются в одной authority.

Для Core заведены две общие задачи. Предложено проверять полноту объявленных
переходов и передавать сохранённое решение в условия. Смысл исходов и правила
допуска задаёт workflow. [Pri-Fly #30](https://github.com/StenHigh/prifly/issues/30) ·
[Pri-Fly #31](https://github.com/StenHigh/prifly/issues/31)

Verify прошёл 8 пакетов, 138 компонентов и 90 шагов. Compatibility прошёл
5 запусков, 4 сборки и 7 доверенных пакетов. Матрица с v1.58.0 прошла 42+42
сборки и проверила 3708 компонентов. Нативные регрессии проверили `no_work`
в Classic, Profiled, Epic и Fanout, границы длины и несовместимый исход Fix.
GitLab проверен на локальной заглушке до и после отправки запроса.

[Версии, условия совместимости и команды проверки](docs/changes/workflow-audit-fixes.md).

## Выпуск v1.58.0 · 2026-11-29

Ворота verify/compatibility выверены против выпущенного Pri-Fly `v0.13.96`.
Перед выпуском latest stable сверён. Новых выпусков нет.
Classic и Profiled 3.2.0 и Fix 3.0.0 входят в v1.58.0.
Остальные пять пакетов сохраняют байты и версии.
Полный CI `46201008365` прошёл все шесть заданий на merge-коммите `1fe7519`.
PR #20 влит, issue #19 закрыт. Подготовка релиза обновляет только документацию.
Предел описания и opt-in эпик описаны в `docs/releases/v1.58.0.md`.

## Issue #19 — Classic с эпиками на 2026-11-28

Ворота verify/compatibility выверены против выпущенного Pri-Fly `v0.13.96`.
Заметки короткие. Сравнение тегов 0.13.95–96 показывает новый контракт графа
эпика, ожидание ресурса, запрос решения в исходном Run и адаптер Codex.
Основные ворота прошли на исходном дереве и кандидате. SHA-256 official binary
`c1ca18b5c712e4503fa1bede2213aec8543be316d5499a0da28981a2ca57a95e`.
Кандидат verify — 8 пакетов, 138 компонентов, 90 шагов.
Compatibility — 5 запусков, 4 сборки, 6 trusted packages, core-state/41.
Каждый прогон убрал свою запись из registry.
Compiled versions относительно v1.57.0 — 42+42 сборки, 3612 компонентов,
942 проверенные идентичности без конфликта.
Обычный запуск проверен также на выпущенном v0.13.90. Verify и compatibility прошли.

Ветка `codex/issue-19-epic` создана от `c5781bc` в `/tmp/aif-issue-19`.
Classic и производный Profiled 3.2.0 включают новый граф ревью.
Отдельный project launch `epic-classic` включает граф и каталог решений.
Каждая серия допускает три раунда. Для каждой дополнительной серии нужен
текущий ответ из чата. Верхний предел пилота — восемь серий в одном Run.
Нативные пробы прошли до чистого ревью в седьмом раунде после двух согласий
и до `partial` после отказа на втором запросе. D осталась заблокированной
без подтверждений. C сохранила Run ID после ожидания `heavy`.
Живой Codex App Server 0.167.1 проверил коммиты B и C. Новый процесс хоста
принял два ответа из того же чата C. GitLab jobs проверили те же SHA.
MR 2 и 3 слиты последовательно в ветку `epic-issue19-acceptance`.
Core запустил D после двух подтверждений. Проверка D повторена с теми же
слияниями в отдельной authority. HEAD `52b2292396eebe34f76f1f331c0b7204e2239b66`
содержит B и C; оба файла и `sh check.sh` прошли.
Отчёт с ID и SHA — `docs/changes/classic-epic/pilot-0.13.96.json`.
Опубликованный каталог закреплён на v1.57.0.

PR #20 открыт. Первый полный CI для `ef16a19` прошёл проверку эпиков.
Сборка обычного Classic с двумя проектными шагами получила `limit_exceeded`.
Core учитывал возможный путь эпика даже в выключенном режиме.
Обычные профили теперь закрепляют короткий предел этого пути при сборке.
Отдельный пакет `epic-classic` 1.1.0 закрепляет восемь серий по три раунда.
Отчёт живого пилота относится к кандидату 3.1.0 и запуску 1.0.0.

## Issue #17 — проверка собранных версий на 2026-11-10

Ворота verify/compatibility выверены против выпущенного Pri-Fly `v0.13.90`.
Перед задачей latest stable проверен: новых выпусков нет.
Ветка `codex/issue-17-compiled-versions` создана от `15251f6`; исходное дерево было чистым.
Добавлен release gate `tests/compiled_versions.py` и подключён к полному CI с JSON artifact.
База `v1.57.0` и candidate собираются одним official binary с одинаковыми stub skills.
Матрица охватывает восемь packages, три hosts и все package profiles: 42+42 builds PASS.
Проверены реальные SHA-256 3540 compiled components; 918 kind/ID/version identities без конфликтов.
Same identity/different digest даёт `compiled_definition_drift`; derived version допускает новые bytes.
Release-tag pipeline выбирает предыдущий stable tag, prerelease исключены; нет базы — отказ.
Native plan dependency regression: unchanged/repeat/instructions-only/schema-only PASS.
YAML шага и author version1.7.0 сохранены; обе зависимости меняют resolved ref, step digest и compiled version.
Unit11, versions4, folders7, derive, CI YAML и diff-check PASS.
Verify8/132/88 и compatibility5launches/4builds/6trusted/core-state41 PASS.
README и current task-limit release guide различают package remove, project workflows remove и terminal revoke.
Синтаксис remove сверён с official90; пользовательские authority не менялись.
Shipping folders/версии прежние. Все созданные fixture registrations очищены.
Evidence: docs/changes/guard-compiled-component-versions/acceptance.md и results-0.13.90.json.
Исторический profile/2 и миграция уже revoked packages не квалифицировались.
Владелец запросил PR, обновление документации/examples, полный CI и корректное закрытие issue после приёмки.
Добавлен examples/compiled-versions/README.md; обновлены индекс examples и ссылки classic/task-limit.
Команды Markdown-примера исполнены в venv/PyYAML6.0.1: unit11 и matrix84/3540 PASS, JSON сохранён в local evidence.
Создан PR #18 с Closes #17; первый полный CI42826908688 проверяет source eb1ae8b.
Сравнение CI/local обнаружило Python-cache только в агрегированном source digest; compiled records совпали.
Source digest теперь исключает __pycache__/.pyc/.pyo; отдельный unit test покрывает cache и YAML change.
Полный CI повторяется на исправленном source; merge и закрытие следуют после его успешной приёмки.
Tag и каталог не публикуются.

## Документация и примеры на 2026-11-10

Ворота verify/compatibility выверены против выпущенного Pri-Fly `v0.13.90`.
Перед задачей latest stable проверен: новых выпусков нет.
Root README, индекс examples, current task-limit/W6/unified guides и planned release guide актуализированы.
Указан exact source72eb886; статус main/merged отделён от неопубликованного tag v1.58.0 и catalog v1.57.0.
Task-aware public UIUX2.0.0/frozen task1.1.0 явно отделён от owned task3.0.0 и project-copy W6.
Даны clone/install/update, owner file, compile, prepare/start JSON и поддерживаемый continue; naming input принадлежит профилю проекта.
Прямое исполнение Markdown:3 packages × compile/prepare/start/export с task16557 PASS.
Отдельный ready-input driver: ещё3 Run PASS; все6 roots/registrations очищены, active claims0.
W6 contract18 compiles/8 refusals PASS. Документация/examples вне shipping folders; package bytes и версии прежние.
Evidence: docs/changes/configure-task-description-limit/documentation-0.13.90-results.json.

## Реализация issue #3 на 2026-11-10 — PR #16 MERGED, CI PASS

Ворота verify/compatibility выверены против выпущенного Pri-Fly `v0.13.90`.
PR #16 влит в main b5c7be9c2953feefecddcce4739091b766ee0214; проверенный source 72eb8861263d15079d767c6c6106e8c240f738d0.
Full CI42726891572 завершился SUCCESS во всех6 jobs. Проверены10 ZIP digests и22 JSON reports.
Shipping matrix CI16 cases/31 Runs и examples3 cases PASS; package sources/probe SHA совпали с локальной приёмкой.
Дерево merge commit совпадает с проверенным source. Последующая запись итогов меняет только документацию и evidence.
Evidence: docs/changes/configure-task-description-limit/ci-0.13.90-results.json.
Core #22 CLOSED/completed, capability опубликована в90. Обе подписи manifest и SHA-256 official binary проверены.
Binary /tmp/aif-core22-v0.13.90-6ekqrzte/prifly, SHA256 db8a158149088e6f9bfb9df3ebe5fc97e1b57942a620c78b65841f5c996bd984.
Владелец явно выбрал продолжить пакетную реализацию после released qualification.
Реализованы classic/profiled/fix3.0.0: compile-parameters.yaml, owner project/compile-values.yaml,
task_description_limit integer1..9007199254740991, default12 000, owned task1.2.0.
Удалён external contract_schema_task; все потребители трёх пакетов используют schema_task.
Это major type change. Frozen native contracts и остальные5 shipping packages не менялись.
Profiled получен штатным derive. Генератор contracts пропускает parameterised owned schema;
manifest1.2.0/SHA25636c5f25d прежний, current bindings lock исключает task classic/fix.
W6 project-copy bundle3.0.0 использует schema_task; installer поддерживает profile5.
Baseline90 и candidate verify8/132/88, compatibility5/4/6trusted/core-state41 PASS.
Unit122, versions4/folders7/derive, generators --check, W6 compiles18/refusals8 PASS.
Пилоты native classic fast route: full task16557 через6 readers, partial→continue,
verify3/review2/fix2, succeeded; narrow12000 refusal schema_invalid, restore32000 continue PASS.
Standalone fix16557 repair/check succeeded. Boundary/shared-authority/update classic pilots PASS.
Финальная matrix16 cases /31 Runs /42 full task reads с --jobs3 PASS;19 roots/registrations удалены:
docs/changes/configure-task-description-limit/shipping-0.13.90-results.json.
Новый driver tests/probes/shipping_task_limit.py; все fixtures disposable и чистят собственные claims/registry.
Engine evidence: docs/changes/engine/release-0.13.90.md и JSON рядом.
Ready examples отдельно:3 prepare/start/export PASS; ещё3 очищенных authority,22 всего.
README трёх пакетов, examples/task-description-limit, W6, release guide и draft v1.58/catalog подготовлены.
Published catalog pins остаются v1.57.0; tag/Release не публиковались. Local native acceptance и exact-source CI PASS; PR #16 MERGED.
Чистая ветка codex/task-description-limit-implementation основана на origin/main.
В неё перенесены только issue3 commits; Core21 изменения остались в своей ветке.
Local implementation source b598b5d; исходная codex/issue-3-task-description-limit/d87e211 сохранена.
Pinned reproducer ea80f473 доступен через исходную публичную ветку.

## Подготовка change для issue #3 на 2026-11-10

Ворота verify/compatibility выверены против выпущенного Pri-Fly `v0.13.89`.
Перед подготовкой и native-проверкой change latest stable проверен: новых выпусков нет.
По issue #3/comment 6751418651 подготовлен docs/changes/configure-task-description-limit/:
proposal, design, tasks, baseline, native evidence и опубликованная задача Pri-Fly #22.
Проект выбирает предел task.description; default сохраняется 12 000, пример настройки 32 000.
Нужен единый эффективный контракт до prepare/start для всех потребителей task.
Update сохраняет owner-настройку; существующие Run не меняются, continue не подменяет контракт молча.
Released 0.13.89 projectSetWorkflowSetting меняет только configuration.default объявленного input.
Native generic fixture подтверждает эту границу и наследование схемы в derived root.
Авторские package profiles собирают согласованный task 32 000 и пропускают его через root/child/worker.
Это finite presets; проект не может объявить своё число через profile selection.
Standalone compile --value также собирает task 40 000 в source без profiles.
Но prepare/start не принимают --value; без него source компилируется заново с unresolved values даже после import.
Core gap относится к owner-конфигурации compile values для project launch, а не отсутствию подстановки схем.
Probe tests/probes/task_description_limit.py: 8 length cases / 3 succeeded Runs на official 0.13.89.
Default 12 000 и expanded 32 000 boundaries PASS, Unicode diagnostics точные, все 6 schema refs совпадают.
Полные task bytes и состояние прежних Runs сохранены; prepare/refusals read-only по files/packages/Runs/claims.
Временный root/одна monitor registration удалены; active claims 0.
Evidence: docs/changes/configure-task-description-limit/native-0.13.89-results.json.
Python JSON Schema проверил 12 000 valid и 12 001/16 557 maxLength refusal по /description
для трёх одинаковых task 1.1.0 schemas classic/profiled/fix; derive --check PASS.
Versions 4 / folders 7 / derive PASS. Пакетная реализация, update и continue остаются отдельной приёмкой.
Shipping bytes/версии, рабочая authority и Core не менялись; issue #3 остаётся открытым.
Создана https://github.com/StenHigh/prifly/issues/22 с исходным consumer #3, C1–C8 и полными командами.
Pinned reproducer ea80f473 опубликован в codex/issue-3-task-description-limit.
Следующий этап — released capability Core #22, затем пакетная приёмка A1–A10; #3 не закрыт.

## Исправление CI на 2026-11-09

PR #15 влит в main `4323276` 2026-11-09.
CI main42661120199 завершился SUCCESS во всех 6 заданиях.
Отдельный report transport42661120682 также получил SUCCESS.
Проверены 10 ZIP digests и 21 JSON-отчёт именно для merge commit.
Готовность CI main подтверждена. Приёмка PR и main сохранены отдельно.
Результаты main: docs/changes/engine/ci-installation-0.13.88-main-results.json.

Ветка `codex/fix-ci-install-pins` основана на main `76e7b8b`.
Ворота verify/compatibility выверены против выпущенного Pri-Fly `v0.13.88`.
Прочитаны заметки версий 0.13.87 и 0.13.88.
Версия 0.13.87 поставляет справочник runner; 0.13.88 добавляет необязательные входные данные именования.
Эта задача не включает именование и не обновляет установленные project runners.

Исходный fix_check/install воспроизвёл `project_workflow_commit_mismatch` на official 0.13.88.
Исправленный тест сначала публикует пакет, затем каталог с точным commit пакета.
Проверка origin и всех установленных файлов прошла; новый Run завершился `succeeded`.
Все пять скачиваний установщика CI получили ограниченные повторы и timeouts.
HTTP-стенд подтвердил 504→200, один запрос при 404 и шесть запросов при постоянном 503.

Verify прошёл для 8 пакетов, 132 компонентов и 88 шагов.
Compatibility прошёл для 5 launches, 4 builds и 6 trusted packages; seal — core-state/41.
Проверки версий (4 теста), структуры папок (7 тестов), derive_profiled, YAML и shell прошли.
Full CI42648113238 на source `5a6fc5e` завершился SUCCESS во всех 6 заданиях.
Focused CI42648113860 также получил SUCCESS. Проверены 10 ZIP digests и 21 JSON-отчёт.
Все отчёты с версией указывают 0.13.88; SHA-256 бинаря совпадает с official release.

Наборы fix (28 cases), feature (35 cases) и native queue (3 cases) прошли.
PR #15 влит; финальная фиксация результата main меняет только документацию и evidence.
Код тестов и оба CI workflows совпадают с проверенным source.
Все восемь shipping packages, contracts и каталоги совпадают с main `76e7b8b`.
Движок, classic/profiled и рабочая ветка отдельного расследования не менялись.
Evidence: docs/changes/engine/ci-installation-0.13.88.md и JSON рядом.

Roadmap в PR #14, production Light и Core migration issue #21 остаются отдельными работами.

## Состояние на 2026-11-02

Ворота verify/compatibility выверены против выпущенного Pri-Fly `v0.13.86`.

Опубликован v1.57.0 / sourceee76702, PR#13 MERGED. Unified `/5`: classic/profiled/fix/UIUX2.0.0, feature1.4.0,
shared schema closure1.2.0 → frozen1.0.0. Историческая приёмка85 сохранена
в docs/changes/adopt-unified-composition-v5/acceptance.md. Она включает реальные
Chromium/UI/UX sessions и отдельный private backend pilot; их границы прежние.
Core #15 закрыт в86. Подписи, managed update и именованный public-import Run
на опубликованном86 прошли. Новые runtime/schema изменения пакетам не нужны;
минимум86 выбран для рабочего сочетания composition + naming.
Текущий release guide: docs/changes/adopt-unified-composition-v5/release-guide.md.
Native shipping measurement матрица добавлена в CI: classic/profiled clean,
repair, disabled, continue, permissions; fix clean, repair, disabled.
Локальные ворота86 PASS: 122 unit, verify8/132/88/3hosts, compatibility5/4,
13 native cases, public-import Chromium с2 scripted readers и W6 contract18+8.
Снимки: docs/changes/adopt-unified-composition-v5/qualification-0.13.86.md.
Первый PR CI обнаружил private/shared schema mismatch только в disposable
parallel fixture. RED воспроизведён; fixture aliases исправлены без смены
shipping workers. Контракт3hosts и все17 Chromium parallel cases PASS.
Catalog8676887 закрепляет пять новых pins; остальные три прежние.
Full CI41483421499: все6 jobsSUCCESS; focused41483421325SUCCESS.
Public tag/default add+old-tag update: 5packages×3hosts×2modes=30nativebuildsPASS,
exactbytes/explicitdeps/ownerfiles/local-editrefusal/cleanupPASS.
CI ZIPdigests и13reports проверены. Публичная часть consumer#9 принята.

- **Issue #9 — историческое исследование transport (2026-10-31):**
  2026-11-01 владелец согласовал полный автоматический цикл и отдельный Core issue.
  Создан StenHigh/prifly#14: project measurement внутри child repair/repeat и
  явная передача нового carrier следующему reader. В issue есть pinned generic
  reproducer, root-positive/nested-negative, C1–C8 и границы effects/совместимости.
  Core сначала проверяет существующую композицию; новый transport/runner не нужен.
  Полный CI41229071851/source95ea2cb теперь SUCCESS, focused CI прежний SUCCESS.
  Найдена Core-сессия «Load project context»; текущие tools не дают send/handoff
  в существующую сессию. Сообщение не отправлено; готовый текст в change/handoff.md.
  После опубликованного v1.56.0 создана codex/issue-9-check-report-transport
  от mainb4cf19e. Fetch: новых изменений нет; latest stable прежний0.13.82.
  Кандидат контракта: optional reports:[ArtifactRef] внутри existing implementation.
  Generic native fixture использует reserved output slots, report/log refs,
  public export, child repeat и project extensions; shipping8 bytes прежние.
  Success/repair/failed подтверждают исходные refs/bytes после удаления producer
  Attempt directory, immutable basis/results и honest blocked→partial для failed.
  Root measurement исполняется один раз, reader после child repair — дважды.
  Вставка на существующий round.repair→fixed получает
  project_extension_unknown_workflow: round (known: transport).
  Это root-only boundary, не отсутствие artifact transport в Core.
  Continue переиспользует stages с новыми output refs; исходные report/log refs
  внутри carrier нужно сохранять явно. Финальная native матрица4 cases/5 Runs PASS:
  success, repair, failed и reviewed continue от cycle; source Run неизменён,
  produce/measure переиспользованы. Все12 negative exports отказали ожидаемо:
  unknown→not_found, missing revision/substituted digest→integrity_failure.
  Каждый case: active claims0, registry entry1 удалена, temp dirs удалены.
  Static versions4/folders7/derive --check PASS. Отдельный CI workflow сохраняет
  report-transport-results; actual shipping bytes/версии не меняются.
  Draft PR#12 создан, focused CI41229072017/source95ea2cb SUCCESS.
  Artifact скачан: те же4 cases/5 Runs, expected export refusals/cleanup,
  official binary SHA-256 прежний. Полный verify41229071851 завершился SUCCESS.
  Последующий docs commit только записывает evidence.
  До shipping реализации выбрать поддержанный project-owned measurement и
  binding его результата перед reader после repair. Нельзя provision внутри
  read-only verify, подменять step refs или копировать base verify/check-change.
  Полная приёмка actual classic/profiled/fix, disabled/stale/unknown/live LLM
  пока не заявлена. Change: docs/changes/pass-check-reports/.

- **Issue #7 — PR#11 MERGED, v1.56.0 опубликован (2026-10-31):**
  Владелец согласовал completed/rejected без обязательного gate для verify fail/no_work.
  Fetch/pull mainf4424dd: новых изменений GitHub нет; latest stable прежний0.13.82.
  Classic root/package1.49.0 обрабатывает дочерний no_work через abandoned;
  штатный derive даёт profiled1.50.0. В shipping деревьях меняются только root
  workflow и README этих двух пакетов; остальные6 packages прежние.
  Verify-once/batch, step contracts и bridge bytes прежние; вложенный fix
  fail/no_work получает тот же rejected без root outputs.
  Новая native матрица проверяет12 cases/28 Runs: before/after fix и fix fail/
  no_work, terminal status/outcome, repeated rejection, continue от verify,
  plan/tree/HEAD/index/untracked owner work/same claim и read-only prepare.
  Versions4/folders7/derive, verify126/83/8, compatibility5/4/4/core-state41,
  unit113 и W6 bundle --check PASS. Native12/28 PASS, каждый stop rejected без
  root outputs; продолжения сохраняют prefix/plan/candidate/same claim, prepare
  read-only. Local catalog install/update обоих packages/3hosts, ready example
  preview/start, cancel/continue и owner edit refusal PASS. Все claims/registry
  entries временных fixtures очищены. Все6 unchanged readability pairs PASS.
  CI сохраняет отдельный classic-verify-outcomes artifact вместо сравнения
  исправленных fail/no_work с прежним дефектом. Negative baseline v1.54.0
  подтверждает failed/unhandled_child_outcome; новая проверка его отвергает.
  README/release guide/catalog entries/examples подготовлены для v1.56.0.
  По разрешению владельца PR#11 MERGED на main1985ae1; annotated tag/GitHub
  Release v1.56.0 опубликованы на том же source. Latest stable перед тегом82,
  новых выпусков нет. Каталог79f01ce закрепляет classic/profiled на v1.56.0/
  source1985ae1; остальные6 pins v1.55.0 прежние. Public default add/GitHub
  v1.55→v1.56 update обоих packages PASS: exact tag bytes,3hosts, owner extend/
  project preserved, local edit refusal. На public bytes6 Runs проверяют
  rejected/repeated rejected/continue до security, prefix/plan/tree/index/
  untracked work/same claim сохранены; temp roots/claims/registry очищены.
  Shipping/test/workflow bytes source1985ae1 равны qualified sourcea9f94fe;
  CI41219942108: все3 jobs SUCCESS. Новая native матрица12/28 и6 unchanged
  readability pairs PASS; скачанные artifacts точно равны local reports,
  official0.13.82/binary SHA-256 прежние. Финальный docs/evidence commit не меняет
  shipping, tests и CI workflow bytes qualified sourcea9f94fe.
  Старые failed Runs остаются recover_frontier_unsupported; изменение on у
  verify может дать recover_frontier_changed при upgrade. Миграция не заявлена.
  Change/evidence: docs/changes/handle-verify-no-work/.

- **Issue #6 — остальные6 packages выпущены v1.55.0 (2026-10-31):**
  Отдельные части: fanout/fix, test-audit, shared review/UI/UX/feature.
  До bump24 exact build pairs на3hosts (fix2profiles, feature2profiles) PASS;
  YAML objects равны,34 Markdown decoded byte strings сохранены.
  Fanout1.5.0, fix/review-evidence/ui-ux/audit1.1.0, feature1.3.0.
  Classic/profiled bytes v1.54.0 прежние. Короткие ports/schema maps/host pointers
  и executable Python contexts оставлены с причиной в inventory/README maps.
  Shared guards сравнивают metadata+raw Markdown; renamed fixtures хранят свои
  instructions. W6 builder разрешает source в text; generated component bytes
  прежние, manifest1.0.1 закрепляет новые source hashes.
  Versions4/folders7/unit suites10/W6 --check и verify126/83/8 PASS.
  Native local: fix28/audit18/evidence25/fanout3/feature-upgrade1 PASS.
  Standalone install/update6 ×3hosts без других packages PASS; owner bytes
  preserved, local edit refusal. Examples4 reviewed starts/compatibility5/4/4/
  core-state41/parallel contracts3+3/W6 contract18+8/source negative guards PASS.
  CI41207313038 на42e60de: все3 jobs SUCCESS, artifacts feature35/queue3/
  classic8 pairs/W6 native27/parallelUIUX reported17 cleanup PASS.
  PR#10 MERGED fast-forward; annotated tag/GitHub Release v1.55.0 на том же
  exact source42e60de. Центральный каталогe2ba0ed закрепляет все8 entries.
  Public default add/GitHub v1.54→v1.55 update всех6 packages PASS:
  exact origin/tag bytes, standalone3hosts, owner extend/project preserved,
  local edit refusal, registry1/temp root cleanup. Остались только отдельные
  функциональные outcomes issue#7; readability-порции всех8 packages выпущены.
  Прежний fanout choose:no_work → unhandled_child_outcome сохранён и записан;
  issue#7/terminal semantics не изменялись. Evidence: remaining-acceptance.md.

- **Issue #6 — classic/profiled выпущены v1.54.0 (2026-10-31):**
  Fetch/pull main7260962: новых изменений GitHub нет. Latest stable0.13.82 /
  source d010dd3 прочитан: concurrent package install и Git worktree registry
  lock; authoring/API/сохранённые Runs прежние, runtime adaptation не нужна.
  Official archive manifest сверён; binary SHA256
  3b073126921bca3e9d78b7649b51bd20527fd70cf4de44e0d440b5428b7712e5.
  Принятый pinned patch SHA256 d91952033fd67f59098d9eb0ae6b9bcba05f1afa148cc9ccadc91a229df48cf2
  применён без потери последующих изменений. До bump четыре YAML-объекта равны,
  bridge9938 bytes/SHA2568772b0ef8121540cceb00cd912ba005ef434ed7fe467fde6e88913262a1fd24c
  прежние;12 exact build pairs и8 native route pairs PASS. После bump ещё8
  route pairs PASS, включая repaired fresh implementation и известные fail/
  no_work отказы. Versions4/folders7/derive, verify126/83/8, compatibility5/4/4/
  core-state41, blocked/cancel continue с verify PASS. Install/update smoke6 Runs,
  classic/profiled ×3 hosts, preserved extend/project и Markdown edit refusal
  PASS; cleanup0 active claims/1 registry removed/temp removed. Profiled compile
  без установленного classic PASS; negative wrong source и Markdown LF→CRLF
  без context bump отказывают. Новые guards закрывают эти реальные пробелы.
  Classic1.48.0, штатный derived profiled1.49.0. Остальные6 shipping trees прежние.
  Документы/examples/release guide/catalog entries подготовлены дляv1.54.0;
  CI41201130618 все3 jobs SUCCESS на source5d4169b; PR#8 MERGED.
  Annotated tag/GitHub Release v1.54.0 опубликованы на том же source.
  Центральный каталог08ea91f закрепляет все8 записей на tag/commit5d4169b.
  Published default add/public v1.53→v1.54 update classic/profiled PASS:
  exact origin/bytes,3hosts,6Runs, owner extend/project preserved, Markdown
  edit refusal, verify cancel→continue и cleanup PASS. См. published-install-update-results.json.
  Evidence/план: docs/changes/improve-workflow-authoring-readability/.
  Inventory8 packages записан; остальные readability-порции ещё открыты.
  Прежний verify fail/no_work gap вынесен в issue#7; terminal outcome не выбран.
  Ускорение чтения не измерялось, live models не квалифицированы.

- **E3 — локальная квалификация PASS на released0.13.81; финальный CI ожидается (2026-10-19):**
  Pri-Fly#13 CLOSED; новый stable0.13.81/source94b7eb2c прочитан по AGENTS.md.
  Official asset скачан отдельно, archive SHA256 совпал с manifest; binary SHA256
  b2e02b36b2e062aacb4acf2b5cd3a35c0c8aee19379b77c6ff4d5714a22e6f50.
  Tests/probes/feature_check.py обновлён с obsolete negative assertions на
  positive recovery81: before resolve recover_source_unsettled; после resolution
  prepare execute/read-only с сохранением source/claim/candidate/index/HEAD/
  owner/plan bytes. Implement/not_applied succeeded2 Runs; plan/applied сохраняет
  workspace_tree_output_exists/partial bytes, explicit fixture owner move и
  recovery от текущего владельца claim succeeded3 Runs. Read-only control
  succeeded2 Runs; blocked-resume и prefix-mismatch/reviewed configure replay
  также PASS. Всего5 cases, synthetic actors/real CLI/programs/Git,1 workspace
  claim в каждом; fixtures/private HOME/claims очищены. Source cancellation facts
  после replay неизменны. Live model/private provider qualification не заявляем.
  Verify126/83/8, compatibility5/4/4/core-state41, versions3/folders7/derive PASS.
  Docs/plan/examples обновлены; все8 shipping trees равны v1.53.0, canonical
  classic/profiled и Core/server не менялись. Нового tag/catalog не нужно.
  Release/evidence: docs/changes/engine/release-0.13.81.md и -results.json.
  Адаптация тестов/документации committed/pushed63788337e9c1d375f73424b4d71c47bdc7339e4c.
  Remote CI39284492475 пока queued: все3 jobs без runner, тесты не стартовали.
  GitHub Actions degraded_performance, incident https://stspg.io/nrv2k8s68bwn.
  Снимок: docs/changes/engine/release-0.13.81-ci-results.json. Финальная CI-приёмка
  E3 НЕ закрыта. После success всех3 jobs скачать feature-recovery-results,
  проверить версию/hash и writer/control cases, сохранить evidence и обновить план.
  Предыдущий зелёный CI39250210672 на80 не подтверждает текущую адаптацию.
  Другой выпуск81 change — Light frontend/flags опубликованы; E6 issue11 ещё
  OPEN, consumer projection/browser/domain rollout отложены отдельным follow-up.
  Никакие реальные runner files, monitor services и домены не обновлялись.

- **E3 — историческая перепроверка на0.13.80 (2026-10-19, до выпуска81):**
  Latest stable по gh остаётся0.13.80, новых нет; official binary SHA256
  b5bc6d33206281c52afd3b17827e8cd416812d223d091f699d7883a382037a82.
  Повторены plan-cancel/applied и implement-cancel/not_applied на source081931f:
  после inspected resolve uncertain Attempts нет, Run failed/outcome:null /
  cancel_requested:true, prepare отказывает recover_source_unsettled. Native
  record подтверждает сохранение source Run/version, candidate/index/HEAD,
  owner/partial PLAN bytes и Run inventory; новый Run не создаётся.
  Контроль cancel-resume на read-only checks succeeded (2 Runs,1 claim), весь
  quality повторён. Synthetic actors/real CLI/Git, private HOME/temp root и
  claims очищены. Создан Pri-Fly#13; issue body/evidence в docs/changes/engine/
  E3-reviewed-writer-cancellation.md и E3-writer-cancellation-0.13.80-results.json.
  E3 остаётся engine dependency; writer resume не заявляем. Эталонные classic/
  profiled, все8 shipping packages и Core/server не менялись. База ворот80
  подтверждена прежним full CI39250210672; эта задача добавляет только docs/
  evidence и issue, нового package release не требует.

- **Native queue → aif-feature, пакетная CLI-приёмка (2026-10-19):**
  Latest stable по gh по-прежнему0.13.80; official asset скачан отдельно,
  binary SHA256 b5bc6d33206281c52afd3b17827e8cd416812d223d091f699d7883a382037a82.
  tests/probes/feature_queue_check.py:3 cases /5 native Runs PASS — direct,
  required-unavailable partial→continue и read-only quality cancel→continue.
  Private HOME/repository/authority; synthetic assisted actors, real CLI,
  programs/unit-test/Git/full-monitor HTTP. Claim и missing_input prepare не
  создают Run/workspace claim; exact retries без дубликатов; active complete
  отказывает queue_task_busy, continue без selection queue_source_identity_conflict.
  Continuation сохраняет одну workspace claim, tracked/untracked owner edits,
  исходные TaskInput bytes и source Run; quality повторяется для fresh candidate,
  plan/implement не повторяются. После success Task claimed до owner complete;
  native associations сохраняют оба Runs. Full monitor индексирует Runs и
  возвращает exact evidence bytes. Gate warnings честно сохраняет shared session /
  unavailable model; живые actors/browser этим не принимаются. Cleanup PASS.
  Все8 shipping trees равны v1.53.0, classic/profiled/Core/server не менялись.
  Versions3/folders7/derive/feature-unit8, verify126/83/8 и compatibility5/4/4 PASS.
  examples/native-queue даёт intake JSON и opt-in prepare/start/continue/complete;
  docs/index/release guide обновлены, CI regression+artifact добавлены.
  Evidence docs/changes/qualify-native-feature-queue/results.json и acceptance.md.
  Source679e2a1a9da2a15fdff6e23c8f13d60a0610f9ec committed/pushed в main.
  Full exact-SHA CI39250210672 SUCCESS: verify/parallel-ui-ux/call-review-uiux;
  во всех jobs official0.13.80. Downloaded native-feature-queue-results:
  3 cases /5 Runs PASS, cleanup PASS, binary hash совпадает с local release.
  CI artifact12187584155; report SHA256
  8edb7a6515cd87f032130db3aaa5420752f9947f451944c3595fcf02e5023127.
  Данные в ci-results.json; пакетный CLI-маршрут E1/E2 завершён в указанном scope.
  Docs/evidence follow-up [skip ci] сохраняет tested code/inputs/CI/package bytes;
  tag/catalog не требуются, все8 shipping trees прежние относительно v1.53.0.
  Реальный проектный пилот ждёт подходящей задачи; private #2/#5,
  W4 real provider, actual hosts, E3 и E6 Light остаются отдельными работами.

- **W6 — native review/UIUX через project extend (2026-10-17):**
  Реализованы examples/review-uiux-extensions: pinned W1/W2 bundle1.0.0,
  явный producer sealed criteria+implementation, native child review/uiux/combined,
  diagnostic assessment с исходным gate/report refs/digests, seal и post-commit
  files/HEAD/base guard. Installer preview/apply с digest/backup/conflict refusal,
  сохранение /3 и /4 profile; /2→/3. Minimal authored consumer и classic opt-in;
  canonical classic/profiled и все8 shipping trees равны v1.53.0, versions/tag
  прежние. Docs/examples/release guide обновлены. Worker scheduling не эмулируется.
  Verify126/83/8, compatibility5/4/4, static gates/unit10, compile18/refusals8,
  native27 и Core51 PASS. Full exact-SHA CI39038596555 SUCCESS на
  f4e40e79f39dc72bc6251ab8f97b3bd7a4134e47: verify/parallel-ui-ux/call-review-uiux.
  Direct supplemental cancel→continue2, admission/running timeout2, own limits/
  permissions7, storage8MiB refusal/prefix10 preserved и capacity1 queue PASS.
  Budget recovery64MiB выполнял только controlled owner во временном стенде;
  реальные budgets/server не менялись. Results в W6 acceptance/evidence.
  Пакетная часть W6 завершена в описанном isolated sequential scope; docs/evidence
  follow-up не меняет implementation bytes. Private stacks/model/parallel
  admission остаются отдельной qualification по README, не автоматическим PASS.
  Scoped actual combined classic PASS:3 fresh Codex CLI reader sessions,
  actual unittest/Chromium+screenshots,1 Run/claim/local commit, owned cleanup.
  Writer/classic gates synthetic; separate model не аттестована, private
  environment/App/Claude live не qualified. Initial live criteria короткие,
  ambiguity честно warning; shipped example criteria уточнены после live.
  Partial child→parent rejected; после cancel нужен operator cleanup;
  post-guard race может оставить local commit, автоматического rollback/repair нет.
  Новый stable0.13.80 опубликован во время задачи: opt-in profile/4 worktree
  naming (#10), call contract прежний. Binary SHA256
  b5bc6d33206281c52afd3b17827e8cd416812d223d091f699d7883a382037a82.
  Naming не включали; existing /4 не понижается. Server остаётся0.13.79:
  эта задача не меняла deployment и не реализует E6 Light.

- **E6 — Pri-Fly Light, исправление scope интерфейса (2026-10-17):**
  По прямому поручению владельца открыт Pri-Fly#11: настоящий отдельный Light
  dashboard с native task queue/Run associations/review results; target domain
  prify-light.stenhigh.net. Оба существующих monitor0.13.79 дают один frontend:
  отключение scan-root не создаёт упрощённого UI. E1/E2 primitives приняты,
  но product UI цель изначального ожидания ещё не выполнена.
  Реализация поручена Core issue; issue body и E6-A1–A10 сохранены в
  docs/changes/engine/E6-prifly-light.md, registry отмечает requested/not deployed.
  Separate entry, bounded read projection, honest candidate/round/gate status,
  no extra queue/control plane; без mandatory4 reviewers и ложного PASS.
  Полный monitor prifly.stenhigh.net и classic/profiled не меняются.
  Domain rollout/browser evidence — после supporting release, пока ничего
  на сервере не переключали. Latest stable0.13.79, новых нет; shipping8
  package trees/versions прежние. W6 independent и не закрывает E6.

- **Pri-Fly0.13.79 / сервер и remaining plan (2026-10-17):**
  Прочитаны releases0.13.78/79: claim scan#8, owner-reviewed finite storage
  recovery#7 (write storage10), native Call extensions#9/profile3/extension2,
  exact local closure/typed inputs/exports/replay и updated runner guidance.
  0.13.79 runtime прежний относительно78; scoped Core Codex app/CLI accepted,
  Claude live и consumer W6/browser этим не квалифицированы. Official binary
  SHA256d19a97274675f5762d45c550865183d28c30af545cca4c1de35a3fae5c202443.
  Version/folder/derive, verify126/83/8, compatibility5/4/4/core-state41,
  integration/backend/UIUX/audit contracts PASS; public E5 corpus51 PASS.
  Серверный managed CLI signed update0.13.76→0.13.79; old binary backed up,
  оба monitor перезапущены, HTTP200 и executable hashes совпадают с release.
  Проектные runner files/workflow config и owner storage budgets не менялись.
  Все8 package trees равны v1.53.0, classic/profiled не трогали; package bump/tag
  не требуется. Evidence engine/release-0.13.79.md и -results.json.
  W1–W5 выпущены в прежнем qualified scope; E1/E2 есть в stable77. На момент
  этой engine-сверки W6 была planned; её последующая реализация и consumer
  qualification теперь зафиксированы в текущем W6-блоке выше. Issue#9
  пока OPEN; release capability подтверждена независимо. E3 writer cancel,
  прочие hosts/models/private consumers deferred. W5 frontend1–3 прежние;
  4–8 не стали qualified из-за storage API, budget silently не повышается.

- **Документация и runnable examples OpenClaw audit (2026-10-16):**
  По напоминанию владельца AGENTS.md закрепляет docs/examples в той же задаче.
  examples/README.md — index; examples/test-audit — три config Python/Node/
  monorepo, prepare_config.py (явный local base SHA, output вне target tree,
  без перезаписи), preview/start/continue и результат/skip. Extension README
  теперь даёт copy/registration/compile/start своего my-test-audit, явно без
  resumable. Root README и release guide связаны с examples. Последний stable
  по gh release list0.13.77, новых нет. Helper/config selection на3 Git fixtures
  PASS;9 host compiles/3 native project Runs succeeded, reader synthetic.
  Evidence docs/changes/add-standalone-test-audit/examples-results.json.
  Все8 package trees прежние относительно v1.53.0; дополнение вне packages,
  release tag и package versions не меняются, docs/examples публикуются на main.

- **Выпущен v1.53.0 (2026-10-16):**
  source/tag c85306050df060dc4b381ba7512173806250b3a6; openclaw-test-audit1.0.0
  доступен в default catalog, commit9a384ef3f26f553db8b60e60a59cfbbb285e6c0c.
  Все8 записей этого source repo закреплены на v1.53.0/c853060;350 tracked files
  семи прежних пакетов совпадают с v1.52.0, их версии и маршруты прежние.
  Новый namespace openclaw:, pinned embedded OpenClaw checklist/MIT; AIF skills
  не нужны. Самостоятельный workflow, только opt-in project composition.
  Latest stable перед задачей/тегом0.13.77, новых нет. Все5 обязательных ворот,
  unit102, native18, install/update3 hosts без AIF skills, overlay/refusal и
  Classic verify smoke PASS. EOF-only formatting candidate.py сохраняет AST;
  после него повторены unit10, installer/compile3 hosts и native pass.
  Public default-catalog search/add/update, exact source/19 package files,
  overlay preservation и4 native expected scenarios (pass/skip/failed/partial
  resume) PASS; все fixtures/claims/registry очищены. Reader synthetic, без
  нового live LLM/test execution. Ledger docs/releases/v1.53.0-results.json,
  public smoke v1.53.0-published-results.json, guide v1.53.0.md.
  CI source38896539906 и tag38896539536 выполняются; их PASS не заявлен.
  Прежний полный CI38888136979 SUCCESS покрывает неизменные7 package trees.

- **W6 / E5 — call extensions для review/UI/UX (2026-10-16):**
  Открыт Pri-Fly #9: native вложенный workflow через project extend, typed
  multiple inputs, exact refs/outputs/outcomes, budgets, prepare/continue и
  legacy step compatibility. Сохранён body engine/E5-nested-workflow-extensions.md.
  Новый change add-review-uiux-call-extensions: proposal/design/tasks/acceptance,
  W6-A1–A10; review-only/UI/UX-only/combined project recipes. Implementation
  ждёт released stable E5 и собственных probes; сейчас0.13.77 step-only extend.
  Classic/profiled upstream bytes и templates не меняются; project additions
  только opt-in. W1/W2 dependencies; W5 parallel и test-audit не входят в scope.
  Latest stable сверён0.13.77, новых нет. CI тега v1.52.0 теперь SUCCESS:
  38888136979/c639480, оба jobs verify/parallel-ui-ux зелёные; source прежний.

- **Самостоятельный openclaw-test-audit1.0.0, локальная подготовка (2026-10-16):**
  Vendor prefix по уточнению владельца: openclaw-test-audit, namespace openclaw:;
  AI Factory skills не используются. Initial1.0.0, прежнее имя не публиковалось.
  По уточнению владельца отдельный workflow; вставок в classic/прочие маршруты
  нет. Все7 прежних package trees побайтно прежние. Latest stable0.13.77,
  новых выпусков нет. OpenClaw test-audit адаптирован встроенным checklist,
  pinned commit70bfdc2/MIT/source hashes в новом пакете, host skill не требуется.
  Config задаёт original base/round/project patterns/session policy. Quality
  выбирает base→worktree/index+nonignored untracked тестовые пути; empty→skip
  без AI, иначе read-only audit→coverage/freshness evaluator. Report/gate,
  passed/skipped→succeeded, defect/unavailable/stale→partial, invalid prepare
  →rejected. Без edits/repair/commit. Continue повторяет весь quality с теми же
  config/base и сохранённым деревом. Pattern detection и judgement — явные
  границы. Standalone checkout start требует чистое дерево (checkout_dirty);
  незакоммиченная реализация Run проверяется композицией внутри него.
  examples/test-audit-extension даёт отдельный graph+extend: один typed request,
  prepare→inserted audit→evaluate, без магического cross-package import.
  Unit10/folder7/versions3/derive PASS; verify126/83/8, compatibility5/4/4
  (core-state41) PASS на official0.13.77. Native18 expected outcomes PASS,
  включая no-reader skip, defects/blocked/stale, untracked fresh selection,
  partial/cancel replay, extension3 и synthetic3 hosts. Live LLM/test execution
  этим не заявлены; CI добавлен, нового CI run нет. Evidence/source hashes:
  docs/changes/add-standalone-test-audit/qualification.json и acceptance.md.
  Новый пакет не опубликован; tag/catalog/bump общего release/push не делались.

- **Выпущен v1.52.0 (2026-10-16):** source/tag c6394802cb69660fbc12d133750f2fa7cc9bff34,
  review-evidence1.0.0, ui-ux1.0.0, feature1.2.3 доступны в центральном каталоге.
  Catalog commit24d0837; все4 прежние записи/pins сохранены. Все7 shipping
  package trees совпадают с f43eb43/полным зелёным CI38848759987. Classic,
  profiled, fanout, fix побайтно прежние относительно v1.51.2; Core не менялся.
  До тега повторно проверен latest stable0.13.77; новых нет. Version/folder/
  derive, compile/compatibility, unit, integration/parallel contracts и local
  install/update PASS. Release guide docs/releases/v1.52.0.md; examples/small-feature
  даёт task JSON/4 extend modes/reviewed launch. Project integration example
  выпускается вне каталога. Package README сохраняют qualified checkpoint bytes;
  актуальная публикационная инструкция — в release guide и root README.
  Release-tag CI38888136979 запущен, пока выполняется; его PASS не заявлен.
  Published default-catalog add/update всех3 пакетов PASS: exact origin/bytes,
  extend/project overlay сохранены.4 полных Runs succeeded: W1, W2 actual
  browser, feature backend, feature parallel UI/UX repair→fresh acceptance→commit.
  Native2 pairs,0 новых LLM sessions; собственные fixtures/claims/monitor очищены.
  docs/releases/v1.52.0-results.json и v1.52.0-published-results.json содержат
  gates/provenance/actual published smoke. Дальнейшие W1–W5 записи — история.

- **W5 frontend1.2.3 — независимые UI/UX и подключение к feature:**
  Default sequential сохранён; opt-in parallel-ui-ux — Codex CLI, owned loopback
  project adapter, отдельные contexts/identities/Attempts и source pins7 files.
  Checks/security/code review sequential, UI||UX all/wait, original raw reports,
  cleanup до repair/commit, новый candidate/environment/grants после repair.
  Live на7f2f57a:4 actual CLI sessions/2 rounds, defect→repair→acceptance/commit,
  original report/submission/event/PNG hashes проверены. Модель не аттестована,
  App/Claude concurrency unqualified; writer/checks/code readers synthetic.
  Source lineage доказывает неизменность CLI reader process/prompt prefix,
  observe/environment/release/cleanup и6 companion modules; supported begin
  projections совпадают с live checkpoint. В1.2.3 dispatch error bookkeeping
  оставляет unknown до полного evidence callback; cleanup unknown отказывает,
  поздний native refusal после callback сохраняет settled. Unit16 обоих путей
  и fresh native frontend smoke PASS; Core не менялся.
  В8 UI/UX rounds CI7f2f57a/98665bc получил native storage_budget_exhausted;
  failure/log hashes сохранены, это не PASS/timeout. Core budget не меняется.
  В1.2.1 admission проверяет public sealed quality.limit:1–3 разрешены,4–8/
  unknown/ambiguous отказ до writers. Native3 rounds/2 repairs/3 releases PASS,
  reject8 до writers PASS. В1.2.2 pure begin повторяет typed limit guard для
  replay/internal calls: forged/cached admission8 rejected до quality/browser.
  Native hard-guard и обычный frontend PASS, unit16/compile120/79/7/install PASS.
  Sequential/backend диапазон1–8 сохранён. Legacy verify на7f2f57a полностью
  SUCCESS: default feature35/backend parallel24 и все прежние ворота/Classic.
  Его общий CI failed только из-за отдельного UI/UX8 storage negative.
  На5ac14a3 UI/UX job35 SUCCESS, exact log hash/case lines сохранены.
  Финальный source f43eb4389adde5aa6adc1c18228fc70cb0549354: полный
  CI38848759987 SUCCESS, оба jobs parallel-ui-ux/verify зелёные. В exact logs:
  UI/UX35 (cleanup всех завершён), unit16, prototype17; default feature35,
  backend24, compile120/79/7, Classic compatibility и все legacy gates PASS.
  Terminal steps, original35 case lines и SHA256 полных logs записаны в
  feature-uiux-ci-results.json → final_error_refinement. CI без live LLM;
  live4 sessions/2 rounds остаются отдельной qualification на7f2f57a.
  Пакетная часть W5 завершена в заявленном scope Codex CLI/owned isolated
  loopback adapter/1–3 rounds. App/Claude live, разные модели и unknown external
  effects recovery этим не квалифицированы;4–8 frontend rounds отказ до writers.
  Latest stable повторно сверён0.13.77; новых нет, финальные ворота проверены
  именно на нём.233 tracked files остальных6 пакетов совпадают с f95f2c4;
  Core/classic/profiled не менялись. На checkpoint1.2.3 был unpublished;
  теперь опубликован в v1.52.0 (см. запись выше). Перед следующим тегом
  повторить сверку AGENTS.md.
  Guide docs/parallel-ui-ux.md; evidence feature-uiux-*; historical prototype
  frontend-* и backend feature-* сохраняют исходные revisions/scope.

- **W5: parallel UI/UX, отдельная browser qualification (2026-10-16):**
  Implementation0bdc6320b8017ca353dc43091dad4b425cec44c1 committed/pushed main.
  Новый CI38836777994: job parallel-ui-ux SUCCESS,17 actual case lines verified,
  log SHA2568d1dad33c83e141a88b7e4531a037e075e07d9ba04f53c9f32ec4206ec6657b3;
  https://github.com/StenHigh/prifly-aif-workflows/actions/runs/38836777994/job/116767571808.
  Полный CI38836777994 теперь SUCCESS на0bdc632 (verify и parallel-ui-ux);
  terminal jobs/full log hash записаны в frontend-ci-results.json.
  frontend-ci-results.json хранит exact-SHA job/log/case evidence. Bookkeeping
  после implementation меняет только docs, executable sources прежние.
  Latest stable в начале задачи по gh release list —0.13.77, новых нет.
  Новый неопубликованный test graph собирается из неизменных W2 workers/
  schemas/bridges: configure/capture/environment, UI||UX all/wait, точные public
  exports reports, прежние W1/W2 program evaluate/release/finalize. Shipping
  packages не меняются: все324 tracked files семи пакетов совпадают с7d64e7e;
  Core, classic/profiled и feature mode/default прежние. Новых tag/catalog/
  package versions нет. Изменены только tests/CI/docs и тестовый environment
  helper (default handler/port прежние, добавлены injection и port для fixture).
  Full final native/browser matrix17/17 expected assertions PASS, включая
  cancel до reports/после первого/при живом browser, один timeout с активным
  sibling и полным replay, repair с новым candidate/env/двумя Attempts,
  stale UI report после repair, owner edit, wrong origin, shared context/identity
  refusal, unavailable browser, чужой cleanup и interrupted cleanup.
  Настоящие Playwright1.64.1/Chromium156.0.8078.4,17 пар browser observations,
  разные contexts/cookies/localStorage/identity-scoped notes API, screenshot
  hashes, positive overlap операций (не performance comparison).
  Refusal неизвестной identity/no-cookie, динамические порты и EADDRINUSE без
  остановки чужого listener; cleanup только exact owner/session. Native cancel
  не чистит внешнее окружение: controller сначала ждёт собственного browser
  actor, затем release; finalizer убирает только своё и не меняет blocked Run.
  **Shared stand native resource limit1 не допускает параллельную пару:**
  ресурс считает Attempts даже в одном Run; второй reader получает resource_busy.
  Это проверенный named negative: без waiver/увеличения capacity/implicit
  fallback; такой стенд остаётся sequential. External lease не пускает другого
  owner и доступен после owned cleanup. Новый issue Core не требуется.
  Compile3 hosts PASS14 definitions, W2 copies byte-identical; unit14/static7/
  versions3/derive PASS, verify106/70/7 и compatibility5launches/4builds/4trusted
  (legacy state41) PASS. Прежний sequential W2 actual-browser pass также PASS
  с codex-app envelope/deterministic controller, не live App sessions.
  Reports в этой matrix детерминированные; LLM visual judgement/другой model/
  independent reader sessions не заявляются, native App/Claude concurrency
  не проверена. W2 continue сохраняет configuration/round; full feature round
  numbering/admission/pinned frontend adapter/quality/repair/guard/commit —
  следующая пакетная работа. Frontend aif-feature остаётся sequential.
  Результаты/границы: docs/changes/qualify-parallel-implementation-review/
  frontend-qualification.md и frontend-*.json. Два новых CI gates в отдельном parallel-ui-ux job; прежний verify job
  побайтно по YAML-структуре сохранён. Browser cache переносится из исходного
  HOME до изоляции, final17 cases прошли и без явного PLAYWRIGHT_BROWSERS_PATH;
  local PASS не объявляется полным CI PASS.
  Backend exact-SHA CI38833536583 завершился SUCCESS наd515a85, включая
  legacy gates и обе прежние browser matrices. По полному CI log подтверждены
  feature35/backend parallel24/старый W5 fixture25/frontend browser3 lines;
  feature-ci-results.json сохраняет terminal jobs/steps и log SHA256.

- **W5: aif-feature1.1.0, opt-in backend composition (2026-10-16):**
  Implementation d515a856b985a12b2dbb6c519b0f1b13348003a9 committed/pushed main.
  Exact-SHA CI38833536583 SUCCESS, полный CI PASS:
  https://github.com/StenHigh/prifly-aif-workflows/actions/runs/38833536583.
  feature-ci-results.json фиксирует terminal jobs/steps и hash полного log; локальная приёмка
  завершена. Последующие bookkeeping правят только docs/state, executable bytes
  и версии пакета соответствуют implementation d515a85.
  Latest stable повторно проверен в начале: 0.13.77, новых выпусков нет.
  Меняется только отдельный aif-feature: default review_mode=sequential,
  opt-in settings.feature.review_mode=parallel-backend. Configure отвергает
  frontend+parallel до writers; host admission до plan разрешает только явный
  codex-cli adapter. Native checks остаются последовательными, далее два
  read-only readers security/review, common capture, distinct Attempts, all/wait.
  Collector переносит original bytes через public artifact export; program
  aggregate сверяет exact refs/digests/manifest, повторяет W1 и сохраняет
  manifest/raw_base64/provenance. Никакого quality verdict от host collector.
  Repair после settlement, весь checks/readers/aggregate/guard/commit остаётся
  replay unit. Runtime budgets114/128 сохранены, depth5/parallelism2, предел8 rounds.
  Shipped parallel_host.py обслуживает только admission/pair/collection;
  обычные writers/Run control остаются имеющемуся host loop. Native take/template/
  submit сериализованы controller; только actors параллельны. Adapter hashes
  pinned в sealed context, exclusive per-Attempt marker запрещает blind repeat,
  каждый actor имеет собственный evidence folder. Установка сама не меняет runner.
  Новые компоненты initial1.0.0; изменённые feature components/package1.1.0.
  Все233 files шести прочих пакетов побайтно прежние; core/classic/profiled
  не меняются, W1/W2 shared workers/contexts остаются прежними. Source boundary
  и результаты в docs/changes/qualify-parallel-implementation-review/feature-*.
  verify PASS106 definitions/70 source steps/7 packages на3 hosts/profiles,
  compatibility PASS5 launches/4 builds/4 packages (legacy state41), install/update
  PASS с сохранением extend/project и отказом при local upstream edit; static7,
  versions3, derive check, feature unit8 и transport/adaptor unit12 PASS.
  Actual normal CLI readers через final shipped dispatcher PASS: два unique
  sessions, overlap100.940s, unedited submissions/original raw digests, W1 gate
  warnings (unavailable model mapping), current guard и local commit succeeded.
  Author/checks в этой fixture синтетические; live writers, другой model,
  native App/Claude concurrency и parallel frontend не заявляются. Raw exact
  events/submissions в /tmp/aif-w5-feature-live-shipping; derived public
  feature-live-results.json. Полная backend native matrix24/24 assertions PASS,
  включая после-first cancel/edit/timeout, живой sibling после одного timeout,
  partial/commit replay, промежуточный owner edit и семь transport/identity negatives.
  Collector не получает Git workspace, но native effects guard не обходится.
  Targeted fixture задаёт security-before-review: список session task --all
  не обещает branch order; первая ветвь проверяется terminal до cancel/edit.
  Synthetic commit fixture сообщает только actual committed changed_files,
  сохраняя dirty owner work отдельно. Полная default sequential matrix35/35
  assertions PASS, включая frontend/cancel/commit replay и named writer
  negatives; это не35 successful Runs. Actual browser или live Claude/App
  этим локальным повтором не заявляются. Feature validation/evidence сохранены.
  Предыдущий полный CI adoption0.13.77 /8aea794 /38825450834 SUCCESS.
  No tag/catalog/package publication; frontend resources и E3 writer boundary
  остаются отдельной работой. Детали: W5 feature-composition.md.

- **Pri-Fly 0.13.77: совместимость и повторная квалификация W5 (2026-10-16):**
  Latest stable 0.13.77; пропущенных stable между 0.13.76 и 0.13.77 нет.
  Release body перечисляет signed assets; изменения сверены по официальному
  tag/compare. E1 monitor board (#4), E2 native project queue (#5), E4 parallel
  cancellation (#6) выпущены, все три issues CLOSED. Также добавлен recovery
  одиночной nested preparation failure. Очередь opt-in: claim-next не запускает
  Run, reviewed task selection/intent/reconcile сохраняются. Queue-bound
  state/read44 и launch-summary/start4 не подменяют legacy contracts; authoring
  templates, typed inputs/extension и наши host bridges менять не требуется.
  Official Linux AMD64 archive SHA256 fa4b40eb0b13e0b5862f9c8c89707f31aa16fb0d545f3ad5f1419d5aaf02220b
  совпал с release-manifest; binary SHA256 d0848b299c49206aa59a069cc7e924b36f52b883067180018be7fdd4ee85b6aa.
  verify.py PASS: packages7/components100/source steps67; compatibility.py
  PASS: launches5/builds4/packages4, legacy core-state41 unchanged. Static7,
  versions3, derive_profiled --check, W5 compile8/3 hosts PASS. Все310 files
  shipping packages совпадают с сохранённым W5 source-boundaries; Core и
  classic/profiled/feature не меняются, version bump пакетов не требуется.
  Два W5 assertions, требовавшие старый stopping/invalid_input, заменены
  positive terminal cancel/late refusal/idempotent drive/full-reader replay;
  добавлен отдельный abandon/native claim release case. Точечные cancel/replay
  и cancel/release PASS на released 0.13.77; полная native matrix25/25 PASS
  (23 CLI cases + 2 direct synthetic hosts; 2 error-composition named negatives).
  Полная matrix и evidence —
  docs/changes/qualify-parallel-implementation-review/release-0.13.77.md.
  Исторические JSON/CI/live результаты на 0.13.76 не перезаписываются.
  E4 больше не блокирует W5; production report adapter, opt-in W3 composition,
  host capability/dispatch и parallel frontend qualification остаются нашей
  отдельной работой. Sequential default сохранён; свежий live board/queue/LLM
  pilot наших пакетов не заявлен. E3 writer cancellation проверен отдельно:
  feature_check implement-cancel на 0.13.77 всё ещё воспроизводит
  recover_source_unsettled после inspected not_applied resolve, work/claim
  сохранены, собственный stand очищен. Это negative PASS, не recovery success;
  plan-cancel в этом повторе не запускался. E3 issue остаётся prepared локально.
  E1/E2 не требуют дублирующих workflow; применение queue и обновление project
  runners выполняются в выбранном потребителе. No tag/catalog/package release.

Ниже — исторические записи. Их версии, open issues и блокеры отражают состояние
на соответствующую дату; актуальный stable и E1/E2/E4 указаны выше.

- **W5 committed/pushed, qualification CI PASS; production blocked (2026-10-15):**
  Latest stable проверен в начале и перед фиксацией, новых выпусков нет.
  Own graph overlay tests/probes/parallel-review initial1.0.0, builder copies
  unchanged W1 workers/schemas/bridges. Все310 files семи shipping packages
  byte-identical against942269b; core/classic/profiled/feature не меняются.
  Compile8 on3 hosts, native24 (22 CLI + app/Claude direct synthetic), static7 /
  version3 / derive / parse PASS assertions against official0.13.76 SHA03ac3821...
  Candidate/request common; distinct readonly Attempts/workspaces, all/wait join,
  exact sealed artifact export, provenance/no duplicate corroboration inflation.
  Mixed failed/blocked/owner, missing/malformed/stale, owner repair after join,
  full-round partial/early-cancel/timeout replay qualified in backend fixture.
  Inner call/on_error returns normal rejected into replayable root call; missing
  wrapper/root-only wrapper have named recover_frontier_unsupported /
  resume_frontier_ambiguous
  negatives and do not require another engine operator.
  **Native blocker:** after one branch completed, cancel sibling → all Attempts
  settled but stopping/invalid_input; repeated drive same, claim release refuses
  claim_run_active, continue prepare recover_source_ineligible. Reproduced without
  edit and after correct effect_not_permitted for owner edit. No stale PASS,
  forced state reset/claim release or synthetic unavailable substitute. E4 open:
  https://github.com/StenHigh/prifly/issues/6; body/reproducer in W5
  engine-followup.md; distinct from W3 writer E3. Qualification
  matrix includes four terminal named negatives, not full W5 production PASS.
  Actual CLI0.162.1 two sessions sequential and two parallel, four unique IDs,
  source/authority unchanged; parallel overlap73.615s; spans250.669/90.830s.
  Same one code criterion repeated by two readers, all executed/passed; model
  mapping unavailable warning visible, another model not attested. Single paired
  sample/cache/tool variation, not a saving/quality estimate or full feature graph
  benchmark. Private exact events/reports /tmp/w5-live-readers; cancellation
  forensics /tmp/w5-cancellation-evidence. Normal native Runs/claims cleaned;
  cancellation negatives cannot native-release, own generated sandbox removed
  after evidence, own monitor entry removed; not consumer cleanup instructions.
  No production parallel profile: needs E4 fix/requalification, host adapter,
  W3 whole quality/guard/commit composition and separate frontend resources/live
  matrix. App/Claude live overlap unqualified; shipping feature review sequential.
  Implementation7767464878593481818d9f3a7f84017485e42391 committed/pushed main.
  Compile/native CI gates added; full CI38721905656 completed/success on exact
  implementation7767464 / released stable0.13.76:
  https://github.com/StenHigh/prifly-aif-workflows/actions/runs/38721905656
  All existing gates and both actual-browser matrices passed; CI log contains
  all24 W5 case lines, exact head/steps/log hash in W5 ci-results.json. Final
  bookkeeping changes docs only; executable source/package bytes identical.
  Public evidence/status/remaining work in W5 acceptance.md; no tag/catalog/release.

- **W4 committed/pushed, pilot qualified и полный CI PASS (2026-10-15):**
  Implementation commit b5f81614dfc77715ad76420227f7b89f319c80b0 в main;
  https://github.com/StenHigh/prifly-aif-workflows/actions/runs/38663568633
  completed/success на latest stable0.13.76: version/static/all units, compile100
  existing definitions/compatibility, W4 compile13/three-host/one-input negatives,
  classic4/fix28/W1runtime25/W2runtime20/W3runtime35, install/update и W4runtime27,
  actual browser W2(4)/W3(3). ci-results.json фиксирует точный implementation SHA;
  bookkeeping не меняет executable example/package bytes.
  Standalone examples/verified-integration initial1.0.0; все310 files семи
  existing packages byte-unchanged against5d0ed5f, core не меняется. W1 exact raw
  requests/reports + clean committed candidate/exact local bare target → isolated
  merge tree/actual argv commands → read-only final spot checks → fresh guard →
  assess(default)/local CAS/optional project Draft → owner-checked cleanup.
  Source/target/integration/criteria/mode/policy movement refuses old acceptance;
  project auth_money/migrations/dependencies/deploy/business decision binds both
  commits/policy digest. Local intent/ack journal, lost-ack read-only inspection.
  Deterministic exclusive owned session blocks re-entry after unknown write;
  /tmp lifetime is not durable production ledger through reboot/OS cleanup.
  Source pre-commit W3 reports are stale after commit: fresh W1 review required.
  compile13 definitions/three-host + one-input/five named negatives, unit18,
  runtime27 (25 cases+2 hosts), static7/version3/derive/existing compile100/source67/
  packages7/compatibility PASS on official stable0.13.76 SHA03ac3821.... Actual
  final CLI0.162.1 fresh scoped reader succeeded; every code evidence preserves
  method, unedited report/submission, source/authority unchanged. Model mapping
  unavailable warning visible under ignore; another model not asserted. Actual
  mixed-method negative retained in protocol-negative.json; own bridge clarified,
  no evaluator weakening. Final textual bridge separately recompiled/direct/live
  checked; CI repeats full27 matrix on implementation commit. Own Run/claims/
  sessions/monitor cleaned; raw actual events private /tmp/w4-current-scoped-reader.
  Public evidence in W4 change folder, source-boundaries pins worker/bridge bytes.
  GitLab generic contract and offline #1 Draft/repeat/format/foreign-edit/lost-ack
  cases qualified; real client/CAS/lease/credentials/private consumer unqualified,
  #1 stays open. Missing revision prevents unconditional title repair. E3 writer
  cancellation not bypassed. New guide/root README correct one-input/id-tail
  semantics without canonical templates edit. No tag/catalog/release.

- **README: выбор workflow по задаче (2026-10-15):**
  Главная таблица теперь объясняет, когда выбирать каждый из семи workflow и
  какой результат ожидать. Добавлены примеры для feature/review/UI/UX, отличие
  проверочных компонентов от полного цикла, профили feature и отдельная запись
  о pilot/unpublished status. История fix перенесена в версии, совет runner —
  в установку. Изменены только root README и эта запись; package bytes прежние.
  Latest stable Pri-Fly по-прежнему v0.13.76, новых выпусков нет.

- **W3 committed/pushed, pilot qualified и полный CI PASS (2026-10-15):**
  Implementation commit b7e071e25fd52b9347f52b12adfa2990885a4786 в main;
  https://github.com/StenHigh/prifly-aif-workflows/actions/runs/38653153795
  CI completed/success: latest stable0.13.76, version/static/units, compile100 /
  source steps67 / packages7, compatibility, classic4/fix28/W1runtime25/W2runtime20,
  feature install/update, W3runtime35 и actual browser W2(4)/W3(3). Итог прогонов
  записан в W3 ci-results.json; bookkeeping не меняет package bytes.
  Separate aif-feature1.0.0, без source changes в core/classic/profiled/fix/fanout/W1/W2.
  warmup/configure/native fast plan/implement → acceptance call {bounded whole
  quality rounds → current candidate guard → local commit}. Default3/max8 rounds,
  last failure no repair; acceptance114/root128/depth4. Partial commit continuation
  repeats every enabled reader, preserving base/claim/decisions/work. Backend no
  browser; frontend required W2 UI+UX/owned environment+cleanup. W1/W2 copied
  program/schema/bridge bytes identical; own worker pins request/round/candidate,
  complete coverage, task digest and combined gate. Owner/unavailable outrank repair.
  Native2.19.0 fast TASK-FORMAT/explicit @PLAN, retained tracked progress or default
  captured blob bytes; non-pass unconditional capture gets explicit non-executable
  BLOCKED native snapshot, no ready/fake execution/auto classic. Native Tasks are
  executable code/unit/static tests; independent/browser quality is deferred to
  the later owned environment, no circular implementation→future quality dependency.
  Nested product policy/session must match root choice (no silent override).
  Released stable v0.13.76 still latest; all gates against official SHA03ac3821...
  Compile100/source steps67/packages7 + three-host/profile negatives, compatibility,
  local catalog install/update, runtime35, actual browser3/15 screenshots, classic4/
  fix28/W1runtime25/W2runtime20, W3unit8/W1unit14/W2unit14/static7/version3/derive PASS.
  Final exact-scope fresh CLI0.162.1 live frontend → required actual UI/UX passed →
  owned cleanup → local commit succeeded; actual missing prerequisite exit77 →
  required unavailable/source partial → owner supplies prerequisite → reviewed
  full quality continuation → succeeded. 19 unique fresh CLI sessions, unedited
  submissions/reports, original base/one claim/owner work and actual Git outputs
  checked. Another model not attested; warnings about unavailable mapping visible.
  Earlier actual direct/scoped repair/graceful writer continuation observations
  retained with precise earlier contract scope; actual negatives not counted PASS.
  One auto-review rejected nested outside-task reads; new exact fixture --add-dir
  grants retain sandbox/auto-review and read-only/authority guards. No full-access.
  All own Run/claim/environment/monitor/temp cleaned; raw private events under
  /tmp/w3-live-frontend-scoped and /tmp/w3-live-resume-scoped, public evidence in W3
  change folder. CI includes W3 units/install/runtime/actual browser.
  Forced writer cancel remains recover_source_unsettled after inspected applied/
  not_applied resolve (cancel_requested); source/work preserved, no fake resume.
  E3 issue prepared locally engine-followup.md; no core changes. A8 partial/read-only
  cancel/replay qualified, this forced-writer portion explicitly deferred.
  No tag/catalog/release; published install requires release task. Private PHP/live
  Claude unqualified; no measured saving against comparable classic task.

- **W2 committed/pushed и полный CI PASS (2026-10-14):**
  Implementation commit 911387ce6cc42e2ec53164f221ce4045bd05b56b в main;
  https://github.com/StenHigh/prifly-aif-workflows/actions/runs/38631695137
  completed/success: latest stable0.13.76, version/static/unit, compile75 /
  source steps46 / 6 packages, compatibility, classic4, fix28, W1 runtime25,
  W2 runtime20 и actual browser4. Финальные scoped UI/UX bridges прошли ещё
  отдельную live acceptance четырьмя unique fresh Codex CLI0.162.1 sessions
  с require_separate_session=true: failed/partial → separate owner repair →
  fresh checks → warnings/succeeded. Only independent-model mapping unavailable;
  другая модель, live Claude и actual private PHP consumer не заявлены.
  Canonical classic/profiled/fix/fanout и W1 executable bytes прежние.
  Unsafe full-access запуск auto-review отказал даже после разрешения;
  выполнена безопасная альтернатива workspace-write + per-command auto-review.
  Root files/docs отметили commit/push/CI; bookkeeping не меняет package bytes.
  W2 unreleased, tag/catalog отсутствуют; #2 consumer qualification остаётся
  открытой. Следующий proposed change — W3 bounded feature workflow, без core
  dependencies; UI profile может использовать квалифицированные W2 components.


- **W2: fresh CLI qualification после разрешения владельца (2026-10-14):**
  Новых stable Pri-Fly нет; ворота выверены против выпущенного `v0.13.76`.
  После разрешения пользователя auto-review вновь отклонил danger-full-access:
  prompt не обеспечивает техническую изоляцию системы/credentials/network.
  Вместо blanket override использован штатный Codex --approve-for-me:
  workspace-write sandbox сохранён, расширение конкретных bounded fixture
  commands проходит auto-review. CLI0.162.1 не принимает одновременно
  --sandbox и --approve-for-me; launcher поправлен, default CI mode прежний.
  Первая реально исполнившая shell сессия дала natural UI failure, но добавила
  native model_profile.unavailable_reason (invalid_usage), чужой UX scenario и
  selectors в exact URL locator. Report/submission сохранены неизменёнными,
  стенд очищен; это не acceptance PASS. Уточнены только собственные W2 UI/UX
  bridges и neutral probe serialization guidance: exact lens/check scope,
  observation JSON string, locator=exact URL, native profile literal reason.
  Classic/profiled/fix/fanout и executable W1 не менялись; новые W2 initial
  components остаются 1.0.0 до первого выпуска.
  Повторный live case на финальных bridges — PASS: четыре уникальные fresh
  Codex CLI thread IDs, request require_separate_session=true, actual browser
  и visual screenshots. Unedited UI/UX reports source failed → native exact
  gate failed/blocking=true → partial; separate deterministic owner repair и
  reviewed continue → fresh UI/UX passed → exact gate warnings/nonblocking →
  succeeded (только unavailable independent-model mapping). Другая модель
  не заявлена. Проверены unchanged candidate и authority version от readers,
  один claim/base, owner work сохранён, свои environment/claim/monitor очищены.
  Fresh reports/IDs/event-prompt-report hashes/exact source+resumed gates:
  docs/changes/add-ui-ux-review-components/fresh-cli-observations.json;
  initial protocol negative — protocol-negative.json. Private full task/event
  logs оставлены в /tmp/w2-live-scoped, без публикации user config/credentials.
  Scope compile75/source steps46, unit14/static7/version3/derive — PASS;
  ранее runtime20, browser4, W1 regression25/compatibility — PASS. Расширение
  constraints только в bridges; CI повторит complete suite после push.
  W2 полностью подготовлен к commit/push, без tag/catalog/release. Actual
  private consumer/PHP stack (#2), другая модель и live Claude ещё не выверены.
  W3–W5 proposed; fresh sequential review — prerequisite evidence для W5,
  не утверждение о проверенной parallel implementation.


- **W1 committed/pushed; следующий change W2 реализован локально (2026-10-14):**
  По поручению владельца W1 и все planned change отправлены в main:
  d6de664d84aa920dcb6e3d26561b4fc0b0655225. Перед push fetch/rebase сохранил
  чужие 835f722/99e698a с live acceptance aif-fix. CI W1 — success:
  https://github.com/StenHigh/prifly-aif-workflows/actions/runs/38619928193.
  Теги/каталог/релиз не выполнялись.
  Следующим взят W2 без engine changes: aif-ui-ux initial 1.0.0,
  configure → quality {capture → environment → UI → UX → evaluate → release
  → finalize}. W1 schemas/helper/bridge скопированы byte-identical под прежними
  IDs; compile gate проверяет равенство. Установка самодостаточна.
  Собственные aif-product schemas/steps/graph связывают lens/scenarios/profile/
  owner с W1 request digest и current Git candidate. Browser evidence дополнительно
  проверяет полное покрытие scenario IDs, viewport и ready test origin. Finalize
  повторяет candidate snapshot после release и связывает cleanup owner/session.
  Project-assisted ensure/release — declared external_write/reconcile_required;
  UI/UX — none/read_only. Один compatible profile, unique contexts/session/ports
  по умолчанию; shared resource сериализует Attempts, runner lease — gaps/lifetime.
  Cancellation bypasses tail: operator reconciles/cleans только exact own session,
  затем reviewed continue повторяет quality с сохранённой работой. Реальные
  API/DB mutations не разрешаются полем allowed_operations под effects none.
  Standalone docs/product-review-environment.md закрывает generic contract/example
  portion #2; actual PHP/private consumer qualification не заявлена, issue открыт.
  Classic/profiled/fix/fanout и W1 executable bytes не менялись.
  Ворота выверены против выпущенного Pri-Fly `v0.13.76`; новых stable нет.
  Unit/lifecycle14 + две RED canaries scenario coverage/cleanup identity,
  static7/version3/derive, verify (6 packages, 75 sealed steps/workflows,
  46 source steps) и compatibility — PASS. W1 regression25 — PASS.
  Actual Playwright1.64.1/Chromium156.0.8078.4 fixture: desktop1280×800/mobile375×800,
  keyboard/empty/error/loading/save, defect→separate owner repair→fresh checks,
  cancellation/operator cleanup/resume и missing server. Это browser evidence
  с deterministic assertions, не LLM independence.
  Отдельный current Codex-app/shared live Run: реальные screenshots/code/flows,
  source mobile scrollWidth816 и save dead end → failed reports/partial; separate
  deterministic repair → fresh current-host UI/UX reports → succeeded. Четыре
  read-only reader deliveries, два Runs, owner work/base/claim сохранены,
  собственные стенды/claims/monitor очищены. Worker SHA256
  4dfc3de4ec56c1f481389093f284d525586b0163553d66ff8a212375124a4f16
  совпадает с финальной source и live fixture. Не независимая сессия/модель.
  Codex CLI0.162.1 свежая nested session не смогла запустить shell из-за bwrap;
  report не создан, pass не заявлен. Auto-review отклонил danger-full-access
  override из-за доступа к системе/credentials/network; обход не выполнен.
  Claude live deferred. Final isolated W2 runtime matrix20 — PASS; ранее
  один повтор завершился SIGTERM, свой оставшийся Run/claim/
  monitor/temp fixture адресно очищены. Причина SIGTERM не установлена; это
  не объявляется багом Pri-Fly или успешным прогоном.
  W2 acceptance/data — docs/changes/add-ui-ux-review-components/;
  CI добавлены unit/runtime и pinned actual browser fixture. W2 пока локально,
  commit/push/tag/catalog не выполнялись. W3–W5 proposed; E1/E2 не блокируют.

- **Первичная локальная реализация W1 (до commit/push), отдельно (2026-10-14), без изменения Pri-Fly/classic:**
  По уточнению владельца canonical `aif-classic` и производный `aif-profiled`
  остаются эталонными и byte-for-byte прежними; `aif-fix`/`aif-fanout` также
  не менялись. Новый `aif-review-evidence`, initial package 1.0.0, подготовлен
  локально для будущих W2/W3: configure → quality {capture → review → evaluate}.
  Три declared stdlib Python programs на existing local-process/2 и pinned
  read-only aif-review + SEVERITY reader; ни repair, ни commit, ни внешней записи.
  Report привязан к точному request artifact digest и к `git-candidate/1`
  (base/HEAD, logical index, tracked/nonignored untracked bytes, удаления/modes).
  Missing/duplicate/unknown checks, wrong method, required unavailable и stale
  code/criteria дают partial с diagnostic gate; optional skips сохраняются
  warnings по declared ignore/stop. Host session/model declarations различены,
  достоверность prose/реального browser/модельной независимости не аттестуется.
  Quality continue повторяет capture/reader/evaluate, preserving base/claim/work.
  Изменение stopped quality переносит configure; effective contract configure
  даёт recover_prefix_changed, explicit first-stage replay — resume_prefix_empty
  на stable. Не обходим ограничение фиктивным anchor/reset/new checkout.
  Released Linux/amd64 Pri-Fly 0.13.76 скачан в /tmp и проверен по manifest:
  archive b44d98b37093d99415a82c4020bb8dd2452f0ec98dbf2078a0cd1d1f0e2fb720,
  binary 03ac382112a12001ea9e2a86e5a20db2d5e24ec79ce5339f6257c473d0f3322d.
  Stable повторно сверен после работы, новых выпусков нет.
  14 unit tests + две RED canary (candidate/request guards), static7, versions3,
  derive, verify (5 packages, 65 sealed steps/workflows, 38 source steps),
  compatibility, 4 classic runtime probes и 28-case fix matrix — PASS.
  W1: 25 synthetic-host cases до finish, including 3 host bindings, blocked/
  cancelled/chained resume, contract-change reuse/refusal, — PASS. Сценарии
  synthetic host не объявляются LLM или browser pass.
  Отдельный живой current Codex-app/shared smoke на AI Factory 2.19.0 skills:
  реальная arithmetic command exit 0 + unavailable optional browser → succeeded
  с warnings; required browser → partial при session verdict pass. Final worker
  digest совпадает с live evidence. Свежая независимая сессия/другая модель и
  настоящий browser этим наблюдением не проверены. Все свои стенды/claims/
  monitor entries очищены. Матрица/данные/границы —
  docs/changes/add-explicit-review-evidence/{acceptance.md,runtime-results.json,
  live-observations.json}. CI дополнен W1 checks; remote CI не запускался.
  W1 status local accepted/unreleased; W2–W5 остаются proposed. W4 исправляет
  понимание extension inputs отдельным guide, не эталонными templates.
  Тег/каталог/публикация и commit реализации не выполнялись.

- **План заимствований Software Factory (2026-10-14), без реализации:**
  stable повторно проверен: Pri-Fly `v0.13.76`, новых выпусков нет; прежние
  ворота выверены против него, нового прогона для документации не выполняли.
  По поручению владельца оформлены пять независимых proposed change в
  `docs/changes/` (реестр — `docs/changes/README.md`), каждый с proposal/design/
  tasks, зависимостями и нумерованными критериями приёмки: W1 explicit review
  evidence, W2 UI/UX components, W3 bounded feature workflow, W4 verified
  integration handoff, W5 parallel implementation review qualification.
  W1 первый; W2 требует W1 и согласованную среду #2; W3 требует W1 и W2 для
  frontend; W4 требует W1; W5 требует W1–W3 и живую sequential acceptance.
  Existing #5 (candidate-preserving baseline) и #2 (environment lifecycle) —
  применимые P0 prerequisites, #1 — GitLab publication contract для W4.
  Issue aif-workflows #4 уже CLOSED по свежей API-проверке; старые записи ниже
  отражают состояние прошлых сессий. Живые наблюдения после локального snapshot
  не копировались сюда и не выдаются за повторную приёмку этой сессии.
  В released 0.13.76 extension уже допускает один typed input binding;
  устаревшие комментарии наших templates исправляются при W4, не сейчас.
  В StenHigh/prifly созданы отдельные engine issue:
  E1 P2 — https://github.com/StenHigh/prifly/issues/4 (run board view),
  E2 P3 — https://github.com/StenHigh/prifly/issues/5 (durable project queue).
  Точные тела сохранены в `docs/changes/engine/`; E1/E2 не блокируют W1–W5.
  E3 не создан: только при воспроизводимом runtime/host contract gap из W5.
  Executable YAML, schemas, bridges, versions и catalog не изменены;
  реализация, релиз и публикация локальных change не выполнялись.

- **Живая приёмка трёх bridge v1.51.2 (2026-10-13) — PASS:**
  Latest stable проверен: Pri-Fly v0.13.76, новых выпусков нет.
  Пользователь подтвердил остальные пункты финальной приёмки; в этой сессии
  проверяли только естественный verdict при required dependency unavailable.
  3 изолированных Run, 15 уникальных accepted fresh Codex CLI reader sessions,
  настоящие AI Factory 2.19.0 skills/scripts/references. Checks/security/review
  сами выбрали pass + blocked, blocking=false; root partial с exact исходным
  gate, без repair/commit. После восстановления original dependency bytes
  reviewed continue → новые checks/security/review → local commit/succeeded.
  Один claim 1→2, source/base/owner work сохранены; все стенды/claims/monitor
  очищены. Full security audit реально исполнился во всех 5 security Attempts.
  Controller не редактировал ни verdict/gate, ни summary; expected verdict
  и asserts оставались вне host prompt. Первоначальный resumed review draft
  checks-фикстуры был отвергнут model_profile_reason_missing; сохранён отдельно,
  стенд очищен. Уточнён только neutral report schema context (dedicated reason),
  checks case повторён fresh hosts и прошёл. Это оформление report, не новый
  дефект routing/пакета. Warmup/fix/commit — deterministic setup, live evidence
  относится к readers; другая модель не заявлена. Пакеты не изменены, bump нет.
  Воспроизводимый manual probe tests/probes/live_readers.py, отчёт и JSON:
  tests/probes/results/aif-fix-bridge-1.0.2-live.md. Не включён в CI: расходует
  настоящий configured Codex host usage. Issue #4 закрыт completed; приёмка:
  https://github.com/StenHigh/prifly-aif-workflows/issues/4#issuecomment-6150208132.

- **Уточнение bridge к v1.51.2 / aif-fix 1.0.2 (2026-10-13):**
  выверены против выпущенного Pri-Fly `v0.13.76`; новых stable нет.
  Живой повторный пилот v1.51.1 подтвердил blocked pass во всех трёх readers,
  пустой short_checks report и chained resume:
  https://github.com/StenHigh/prifly-aif-workflows/issues/4#issuecomment-6133548812.
  Уточнены только check/security/review bridges: verdict — пригодность отчёта,
  gate.status — доступность/результат проверки. Установленная required missing
  dependency: usable pass + blocked gate; verdict blocked — невозможность
  пригодной оценки с обязательным diagnostic gate. Usable needs_revision
  маршрутизируется так же. 3 contexts/3 steps/2 quality workflows/root/package
  версии 1.0.2; graph/effects/schemas/warmup/build и classic/profiled/fanout
  byte-for-byte не менялись. Static10, derive, verify (59 components/34 steps),
  compatibility, 28 runtime cases и 4 classic probes — PASS; ещё 3 blocked
  needs_revision/resume cases — PASS. Собственная проверка real add/update из
  local Git origin: partial blocked quality 1.0.1→1.0.2 prepare accepted,
  frontier quality/reuse warmup+build, fresh gates/commit succeeded. Partial
  на deliberately withheld commit после accepted quality: recover_prefix_changed
  at quality, reviewed --from-stage quality → succeeded. В обоих один claim 1→2,
  base/owner work сохранены, source/tree при prepare не меняются. Exploratory
  cancel delivered writable commit: resolve not_applied settles failed with
  active cancel, prepare recover_source_unsettled; это source guard, не bug
  пакета. Стенды/claims/monitor очищены. Evidence:
  tests/probes/results/aif-fix-bridge-1.0.2.md и JSON рядом.
  Собственные tests — synthetic host + released CLI/Git/capture, нового LLM
  пилота/модельной независимости не заявляем. 1.0.0→1.0.1 full warmup replay
  остаётся непроверенным. Выпущен signed v1.51.2, source commit
  `0e93c36672e23ac404463f815cb89c7c3ffe31fe`:
  https://github.com/StenHigh/prifly-aif-workflows/releases/tag/v1.51.2.
  Центральный каталог `e11069d467d67567ad224089556aa955461579b5` меняет только
  aif-fix exact pin; остальные 3 записи остались на v1.51.1. После публикации
  standard catalog search/add, exact origin и 4 полных synthetic Runs — PASS:
  direct, fix-plan, repair-review и blocked-review/resume → succeeded; cleanup
  claims/monitor завершён. tests/probes/results/aif-fix-published-v1.51.2.json.
  CI main green: https://github.com/StenHigh/prifly-aif-workflows/actions/runs/38318122211.
  CI tag green: https://github.com/StenHigh/prifly-aif-workflows/actions/runs/38318683722.
  Issue #4 остаётся открытым на остальные границы живой приёмки.

- **Pilot fixes опубликованы v1.51.1 (2026-10-13):** aif-fix 1.0.1,
  подписанный commit `2be86bf1683951f71c1606f3fb3930ac16af23db` и annotated tag,
  https://github.com/StenHigh/prifly-aif-workflows/releases/tag/v1.51.1.
  Центральный каталог commit `564adde734b4fa1a0573ab7ec3e813d00eb81230`:
  4 entries exact pinned на этот tag/source commit. Published catalog install
  и полный synthetic smoke Run — PASS/succeeded, claims/стенд очищены;
  tests/probes/results/aif-fix-published-v1.51.1.json.
  Разбор и исправления опубликованы в issue #4:
  https://github.com/StenHigh/prifly-aif-workflows/issues/4#issuecomment-6132816375.
  CI tag: https://github.com/StenHigh/prifly-aif-workflows/actions/runs/38309753196.
  До update завершить остановленные v1.51.0 на старом installed contract либо
  отдельно рассмотреть explicit replay по engine prepare; recover_prefix_changed
  at warmup проверен, полного cross-version replay не было. Issue открыт.

- **Живой отчёт пилота #4 и исправления (2026-10-13):**
  https://github.com/StenHigh/prifly-aif-workflows/issues/4#issuecomment-6132513896.
  Released Pri-Fly 0.13.76 по-прежнему latest stable, новых выпусков нет.
  Пилот реально подтвердил escalation pinned aif-fix, отдельный repair и
  partial→cancelled→succeeded chained resume на одном claim 1→2→3; продуктовый
  короткий путь включал repair. Прямой LLM путь без repair, custom/negative
  случаи, intervening edit и отличающаяся модель этим отчётом не подтверждены.
  Подтверждена дыра aif-fix 1.0.0: usable verdict pass + gate.status blocked
  игнорировался choice и приводил к succeeded. Регрессия RED на stable.
  В aif-fix 1.0.1 status blocked имеет приоритет в checks/security/review:
  partial с точным исходным gate, без repair/commit; после восстановления —
  same-version resume и finish, regression GREEN. Внешняя optional QA после
  публикации — warning, не blocked обязательной проверки и не полная приёмка.
  Literal answered_questions.answer="" воспроизводит answered_questions_invalid
  /answered_questions/0/answer на stable; непустое объяснение проходит, typed
  short_checks и ledger остаются "". Новый session-report context у всех 9
  Attempts документирует это и отличает report basis от runtime permission.
  Core/report API не меняли. Отказы --workspace resume override, prepare до
  settled cancel и sandbox authority access — ожидаемые условия, не bug графа.
  audit.sh без npm в PHP environment — проектная интеграция, standing npm
  advisories не исправляются под видом работы над workflow.
  Версии изменённых bridges/9 steps/4 workflows и package/root подняты;
  classic/profiled/fanout byte-for-byte не менялись. Static10, verify, compatibility
  и derive_profiled — PASS. Classic pass/blocked-resume/cancelled-resume
  probes — PASS в прежней границе до следующего handoff.
  Новые runtime cases покрывают 3 blocked usable
  reports и empty-answer отказ/объяснение; полная расширенная матрица запускается.
  Cross-version continue prepare (v1.51.0→1.0.1) — ожидаемый recover_prefix_changed
  at warmup; source run_version и claim tree неизменны. Full explicit replay
  --from-stage warmup не исполнялся, automatic prefix migration не обещается.

- **v1.51.0 опубликован для пилота (2026-10-12):** подписанный commit
  `b3ca8d2a31e9cd2e3da36b38205316f86d6be912`, подписанный annotated tag и
  https://github.com/StenHigh/prifly-aif-workflows/releases/tag/v1.51.0.
  Центральный каталог опубликован commit
  `18b873edb1dbe2b331753d94e9f33e669630e341`: четыре записи pinned на v1.51.0
  и exact package-source commit, новая запись aif-fix доступна по имени.
  Published catalog search/add + полный synthetic smoke Run — PASS/succeeded
  на released Pri-Fly 0.13.76; стенд/claim/monitor entry удалены.
  Артефакт: tests/probes/results/aif-fix-published-v1.51.0.json.
  Пилотные действия владелец передаёт сам по docs/pilot-aif-fix-v1.51.0.md;
  никаких сообщений или изменений в проекте пилота из этой сессии нет.
  Публикация отмечена в issue #4:
  https://github.com/StenHigh/prifly-aif-workflows/issues/4#issuecomment-6130768067.
  CI release tag: https://github.com/StenHigh/prifly-aif-workflows/actions/runs/38294848148.
  Issue #4 остаётся открытым до фактической приёмки пилотом.

- **Выпуск v1.51.0 разрешён владельцем для пилота (2026-10-12).**
  Latest stable Pri-Fly повторно проверен: 0.13.76, новых выпусков нет.
  Новый aif-fix:package/fix@1.0.0; classic/profiled/fanout остаются прежними.
  Центральный каталог получает четвертую запись aif-fix и переводит четыре
  release pins на v1.51.0/exact commit. GitHub release — notes и ссылки на
  результаты; пилотная инструкция — docs/pilot-aif-fix-v1.51.0.md.
  Перед тегом: 24-case runtime matrix одним запуском, 10 static tests,
  verify/compatibility, 4 classic probes и route probe — PASS на stable 0.13.76.
  Issue #4 остаётся открытым на фактическую приёмку пилотом.

- **Issue #4, реализация отдельного aif-fix (2026-10-12):** новый пакет
  `aif-fix:package/fix@1.0.0` подготовлен локально, 42 файла. Основной путь:
  warmup → fix-task → check-change → enabled security → один review-task →
  commit. Escalation: native fix-plan → отдельное исполнение pinned aif-fix;
  ordinary plan/improve/implement/verify/challenge не требуются. Repair —
  отдельный workspace-write Attempt, затем повтор всех включённых гейтов;
  предел 1..8 раундов (default 3), на исчерпании partial с последним gate.
  Runtime decision fix_plan_execution не automatic; true/false preanswers и
  ожидание ответа с --yield-execution/drive на том же Attempt проверены.
  Native capture работает на каждом verdict: blocked planner оставляет
  INCOMPLETE draft, default удаляет engine после capture, custom staged/tracked
  сохраняется. Чужие PLAN/FIX_PLAN не удаляются и не исполняются.
  Security bridge/step получают собственные identities: classic-инструкция
  «нет repair после security» для нового графа непригодна. Общие upstream
  pointers/schema bytes сохраняют прежние ids/version. Classic/profiled/fanout
  byte-for-byte не менялись; derive_profiled --check зелёный.
  Compile-gate включает четыре пакета/три hosts/два fix profiles и отрицательные
  bindings/handler/effects fixtures. Compatibility и 10 static tests зелёные
  на stable 0.13.76. Classic probes pass, blocked→resume, cancelled→resume
  пройдены в границах существующего probe (до следующего handoff).
  Runtime: 24 разных сценария PASS (23-case matrix + focused limit/catalog
  checks); matrix и real-host observation см.
  tests/probes/results/aif-fix-0.13.76.md.
  Реальный короткий Run с AI Factory 2.19.0 дошёл до local commit/succeeded:
  два read-only Explore и свежий reviewer без авторского разговора. Точный
  model_profile выбрать не удалось; warning, не независимый model pass.
  Полный LLM маршрут escalation/repair/resume и автоматический replay custom
  tracked plan не объявлены проверенными. Два явных plan path profiles —
  default и custom; arbitrary paths требуют нового reviewed contract.
  catalog/aif-fix.yaml — подготовленная отдельная запись, search/add проверены
  локальным Git-каталогом. Remote/tag/центральный каталог не опубликованы;
  эта запись служит основанием переноса в ../prifly-workflows с release ref/commit.
  CI дополнен fix runtime matrix. Измерений экономии токенов/времени нет.
  Отчёт добавлен в issue #4 и сверен через API:
  https://github.com/StenHigh/prifly-aif-workflows/issues/4#issuecomment-6129483082.

- **Ворота выверены против выпущенного Pri-Fly `v0.13.76`:** до начала
  реализации aif-fix `verify.py` и `compatibility.py` — PASS на darwin/arm64.
  Архив проверен по release asset digest
  `98eeae48df326eb5108493bd2e24fde5d96505b4fffd2afb67ca260ef92a299c`;
  binary SHA-256 `5df5aceccde63c173d3f38f20426eb9dd131e6c3b0f6511a99002ad874a49f00`.
  0.13.76 доставляет optional launch advice/native choices в generated runner;
  public schemas, графы и Run contracts не меняются. Новому пакету нужны
  понятные title/description, пользователю — `project runners update` после
  binary update. Pri-Fly #3 закрыто с отчётом; Claude pagination/dismissal
  отдельно отложены и не считаются пройденными. Обязательных поправок classic
  нет. Владелец поручил реализацию отдельного fix workflow и runtime probes.

- **Ворота выверены против выпущенного Pri-Fly `v0.13.75` (2026-10-12):**
  `tests/verify.py` и `tests/compatibility.py` с `--binary` — PASS на
  darwin/arm64, архив GitHub release проверен по опубликованному SHA-256.
  Последний CI пакетов (2026-09-30) предшествует этому выпуску, поэтому
  сверка выполнена локально. Runtime probes в этой сессии не запускались.
- **Пропущенные Pri-Fly 0.13.72–0.13.75:** release bodies перечисляют только
  подписанные assets; детали сверены по истории тегов и release evidence в
  исходниках движка. 0.13.72 — прогресс программ (fd 4, `run progress`,
  хранилище 8); 0.13.73 — opt-in `live_output` / `output_limit_bytes` у
  executor (`execution-bindings/3`, состояние 43, хранилище 9, `run output`).
  Наши assisted-шаги этого не требуют; включение — дело проектных программ.
  0.13.74 — `project recover` повторно проверяет отвергнутый output по digest
  против исправленного контракта и сразу ведёт созданный Run. 0.13.75 —
  chained recovery/resume сохраняет унаследованные accepted evidence и outputs,
  работает от текущего владельца claim; исправляет второй continue с
  `resume_prefix_empty`. Новых authoring contracts/schema fields для пакетов
  эти recovery-правки не вводят. Обязательных правок пакетов не найдено;
  ничего не внедрено и отдельного package bump не требуется.
- **Issue #4 (первоначальная редакция, короткий путь внутри classic):** прочитано и сопоставлено с
  declarations; реализации нет. До реализации уточнить перенос проверки
  конфликта с требованиями из implement в fix-task; сохранность существующего
  `.ai-factory/PLAN.md` при общем commit; независимую сессию review-task;
  повтор проверок после repair (включая security, если правка затронула его
  предмет). Plan-specific preflight ответы при auto могут оказаться не
  использованы: маршрут определяется позднее, а `when` знает только profiles
  и preflight answers. Проверка новых bindings ниже; обе ветки до finish
  живьём, repair, escalation и resume пока не проверены.
- **Issue #4, сведение веток (2026-10-12):**
  `tests/probes/route_check.py --binary <released 0.13.75>` — PASS,
  `route-probe/` — отдельный compile-only пакет, не часть classic/profiled.
  Child выбирает planned/local_fix: обязательный `implementation` на обоих
  `succeeded`, native `plan` только на planned (`required_for: []` у child и
  root). Общий tail читает implementation и optional plan. Это компилируется
  без изменения core. Пять отрицательных вариантов — ожидаемые отказы:
  обязательный plan у child и пропущенный implementation — `missing_binding`;
  обязательный plan у tail/root и прямое сведение со ссылкой на producer
  planned — `unavailable_output`. CLI-код у всех —
  `project_compile_invalid_workflow`, flow-код и путь стоят в message.
  Package list до/после равен, Run не создавался, одна запись monitor удалена.
  Это не проверка отсутствия plan при runtime, capture execution или resume.
  Замечания и результат опубликованы с разрешения владельца в комментарии
  https://github.com/StenHigh/prifly-aif-workflows/issues/4#issuecomment-6123197914;
  сохранённый текст сверен через API. Фикстура пока локальная, не в main.
- **Issue #4, первоисточник aif-fix (2026-10-12):** прочитаны
  `lee-to/ai-factory` tag `2.19.0` (`e144f95c89de0d0cb6c9b38dbe8c2907b00dc5ce`),
  `skills/aif-fix/SKILL.md`, docs workflow/skills/plan-files/evolve.
  Skill blob `8317c8d998f4589e4bc80234ae182558e90d61e2` одинаков на теге и
  текущем `2.x` (`ac92bebd9bfef0f326c8581b77b29f74997e797c`). Upstream
  предусматривает самостоятельный bug intake: Fix now без плана; Plan first
  создаёт отдельный FIX_PLAN и останавливается; следующий aif-fix выполняет
  его. При HANDOFF_MODE=1 — Fix now по умолчанию, без вопросов и MCP sync.
  Существующий paths.fix_plan имеет приоритет даже над описанием новой задачи:
  bridge fix-task обязан явно ограничить это текущей задачей, а не только
  передать аргументы. Default FIX_PLAN удаляется после исполнения, custom —
  сохраняется. Regression-first допускает manual/runtime reproduction и
  safe-root-cause fallback при отсутствии полезной проверки; unconditional
  stop на unreproduced в issue — более строгая политика пакета, не upstream.
  Logging и self-improvement patch обязательны в base skill, project overlays
  имеют приоритет. Fix может исследовать через 2–3 Explore sessions; отсутствие
  plan не обещает единственную сессию. Auto triage, переход в общий planned
  маршрут и обязательный downstream review/security — решения Pri-Fly-пакета.
  Документация подтверждает исходное назначение Fix now для короткой ветки;
  реализация не менялась. По последующему поручению владельца выводы и таблица
  отличий опубликованы в issue #4:
  https://github.com/StenHigh/prifly-aif-workflows/issues/4#issuecomment-6123338025.
  Сохранённый текст сверен через API; ссылки закреплены на commit тега 2.19.0.
- **Issue #4, новый комментарий (2026-10-12):**
  https://github.com/StenHigh/prifly-aif-workflows/issues/4#issuecomment-6123457239
  принимает направление и уточнения, но меняет исходную эскалацию: сложный баг
  получает принадлежащий задаче fix-план (`paths.fix_plan` / FIX_PLAN или явно
  объявленный эквивалент), который затем исполняет именно `aif-fix`.
  Автоматического перехода fix → обычный plan/improve/aif-implement не должно
  быть. При адаптации сохранить workspace, исходный base, сделанную работу и
  evidence. Комментарий требует воспроизводимые runtime probes на released
  engine: обе ветки до commit/finish с capture/materialisation; fix-plan
  escalation; repair с актуальным implementation и повтором checks/security;
  остановка после fix/review, blocked/cancelled и chained resume с claims/work/
  evidence и проверкой свежести. Проектные TEST/MR вне upstream, совместимость
  через generic extension fixtures. В чате пока поручено прочитать комментарий;
  реализация и runtime probes этого маршрута ещё не выполнялись.
- **Новый вариант по предложению владельца (2026-10-12):** отдельный launch /
  пакет короткого пути вместо auto-развилки внутри classic. Предлагаемое имя
  `aif-fix`; пользователь выбирает workflow в существующем списке prifly-run.
  Classic/profiled остаются обычным development-маршрутом. Fix-path: warmup →
  fix-task → short checks → enabled security → task review → commit; сложный
  баг внутри того же fix workflow получает native fix-план и исполняется
  aif-fix. Repair возвращает к проверкам нового дерева. Root не требует обычный
  plan; fix-план — собственный артефакт bug workflow. Общие неизменные компоненты
  можно переиспользовать, commit требует bridge с безопасной уборкой только
  принадлежащих Run файлов. Рекомендация ИИ перед выбором — совет, не launch:
  текущий released runner показывает список и ждёт точный ID; правила совета
  можно сначала выразить в runner PROJECT.md. Последующее поручение о
  переработке issue выполнено ниже; реализация пока не начата.
- **Issue #4 переработано по поручению владельца (2026-10-12):**
  https://github.com/StenHigh/prifly-aif-workflows/issues/4 — новое название
  «Добавить отдельный workflow aif-fix с ручным выбором и советом ИИ перед
  запуском». Основной текст заменён целиком, прежние комментарии сохранены как
  история. Auto-selector внутри classic снят; новый пакет/launch выбирает
  человек, classic/profiled сохраняют графы. Escalation через native fix-план
  с исполнением aif-fix, repair с повтором checks/enabled security/review и
  blocked/cancelled/chained resume сохранены в критериях runtime-приёмки.
  Совет до запуска выделен в связанную задачу движка:
  https://github.com/StenHigh/prifly/issues/3 — общий generated prifly-run,
  current host session, declared launch metadata, короткое обоснование и
  ожидание ручного выбора; без hardcoded AI Factory и автоматического start.
  Обе сохранённые пары title/body сверены через API. Код workflow/runner не
  менялся; прежние compile probes не считаются реализацией нового маршрута.

- **Выпуск v1.51.0:** отдельный aif-fix 1.0.0 и четвертая запись
  каталога; classic/profiled/fanout без изменения байтов и версий. Приёмка
  полного LLM-маршрута — пилот.
- **Предыдущий выпуск:** тег `v1.50.0` — `changed_files` до 10 000 путей
  (classic 1.47.0, profiled 1.48.0). До него v1.49.0 — classic/profiled на
  `core:policy/local@4.0.0` (допускает `external_write` для проектных вставок;
  просьба движка ради шага `tests` пилота с Docker). classic 1.46.0, profiled
  1.47.0, fanout 1.4.0 (на 3.0.0, вставок в него нет). v1.48.0 — security
  читает дерево Run (`repository_workspace: read_only`). v1.47.0 — возобновление тем же workflow (`resumable`, ревизия 8). Пакеты продолжения и программа `resume` на Node удалены (владелец:
  workflow — только инструкция). До v1.51.0 каталог содержал три записи.
- **Pri-Fly 0.13.71 (2026-09-30):** ворота зелены. Программы разных Run одной
  authority идут одновременно; `extend.yaml` получил `resources` (проектные
  исключительные ресурсы, `resource_busy`) — пакету объявлять нечего, пилоту
  пригодится для Docker-стека `tests`; хранилище — версия 7.
- **Push и MR (2026-09-30, предложение пилота):** в пакет не берём —
  `merge-request` проектная вставка, push/MR проектно-специфичны, пакет только
  инструкция. Совет пилоту: push — программа `external_write` / `idempotent`,
  MR — отдельный шаг `reconcile_required` с обязательным выходом-ссылкой.
- **Pri-Fly 0.13.70 (2026-09-30):** ворота зелены (все режимы `run_check.py`,
  вставка с external_write). `basis: decision` принимает и ключи
  decision_context; поле отчёта внутри `result` — отказ с `/result/<поле>`;
  `session submit --template` пишет про answered_questions в stderr (проба
  читает stdout — не задевает). Пакет не менялся.
- **v1.50.0 (2026-09-30), находка пилота:** implement не сдавал правку на 282
  файла — `changed_files` maxItems 200 (`/changed_files … at most 200 items`),
  владелец сдал `fail` → `rejected`. Предел поднят до 10 000 (артефакт — файл,
  лимит отчёта 1 МБ его не касается; гейты судят дерево). Маршрут `blocked` для
  implement не вводили. Замер на 0.13.69: Run v1.49.0 отвергнут так же;
  после обновления `project continue` без `--from-stage` переносит warmup/plan/
  improve, implement сдаёт 282 файла, дальше verify/security/review.
- **Pri-Fly 0.13.69 (2026-09-30):** Run с ассистируемым шагом — core-state/41,
  отчёт хоста обязан нести `answered_questions` (пустой список = вопросов не
  было), иначе `answered_questions_missing`; поле — на верхнем уровне отчёта, не
  в `result`. Проба (`run_check.py`) отдаёт `[]`, когда задача несёт
  `question_report: required`. Мосты не менялись: запрета записывать ответ в них
  нет, `improve_apply` из `decision_context` хост отчитывает `basis: decision` по
  инструкции раннера. Ворота зелены на 0.13.69.
- Ранее: последний стабильный 0.13.68 (ворота и вставка с external_write
  зелены на нём, 2026-09-29; 0.13.68 — `run next` core-next/42 с
  `awaiting_host` вместо `idle`, нас не касается; старт сам выводит старые
  издания при нехватке бюджета 512). Ранее: 0.13.67 (
  0.13.67 — отказ `recover_prefix_changed` называет первую изменившуюся стадию и
  подсказывает `--from-stage`). С 0.13.66:
  программа может объявить `external_write` (контракт шага 14,
  `program_external_write`), `retry_class: idempotent` для неё допустим;
  минимальный для classic/profiled — 0.13.64. Найдено пробой: до v1.48.0
  задача security не называла дерево Run (`repository_workspace` пуст), в
  worktree хост аудитил исходную копию. `run_check.py --verdict pass` теперь
  проводит Run через security и требует дерево; на v1.47.0 краснеет.
- **Смена политики и старые Run (замер 0.13.65):** Run, начатый на v1.48.0,
  после обновления до v1.49.0 возобновляется отказом `recover_prefix_changed:
  effective contract changed at stage improve` (с 0.13.67 дописано `; resume
  with --from-stage improve to run it and everything after it again`); с
  `--from-stage improve` —
  стартует, improve и implement заново. Причина названа верно (движку сообщено).
- **Внешняя запись проектной вставки (замер 0.13.66):** шаг-программа
  `prifly-step/1` с `effects: {class: external_write, retry_class: idempotent}` и
  `external_write: {system, operations, target}`, вставленный между review и
  commit, на v1.49.0 собирается (контракт 14) и стартует; на v1.48.0 старт —
  `…pinned policy 3.0.0 admits none, workspace_write; the workflow that admits
  it pins core:policy/local@4.0.0 or later`. Отдельного теста нет: откат
  политики ловит `verify.py`. Ворота зелены на нём: пять + `run_check.py` pass, blocked, `--resume`
  (blocked→verify), `--resume --verdict cancelled`; все в CI.
- **Задание пилоту** (`SMSPlace/PRIFLY-MERGE-REQUEST-STEP-PROMPT.md`, ведёт
  движок, передаёт владелец): выполнено пилотом на v1.47.0 + 0.13.62; догоняющее
  — v1.48.0 + 0.13.64 (`workflows update`, больше ничего). Возобновление:
  `project continue --launch aif-classic --source-run RUN --host HOST`
  (`--prepare`, затем `--expected-launch-digest`).

### Возобновление (v1.47.0)

- На корне classic: `resumable: {from_outcomes: [partial, rejected],
  from_cancelled: true}`. `project continue --launch aif-classic --source-run
  RUN`: точка — стадия, приведшая к finish (у отменённого — отменённая), префикс
  переносится (warmup, plan, improve, implement), дерево передаётся, verify —
  первая выданная задача. `fork.reason: resume_stopped_run`,
  `recovery.reused`.
- Свежесть реализации — инструкцией: мосты verify/security/review судят дерево
  и HEAD, изменённое — `git diff <base_commit>` + неотслеживаемые.
- На 0.13.61 возобновление требовало `workspace:` у launch и повторных ответов
  анкеты; 0.13.62 берёт режим дерева и ответы из исходного Run. `--host`
  передаётся всегда (без него `project_compile_host_required`); `--workspace`/
  `--input` при возобновлении — `resume_input_override`.
- Механизм `continuation` (0.13.58) остаётся у движка для продолжения ДРУГИМ
  workflow; у нас не используется. Прежняя версия с хвостами — тег v1.46.0.

### `blocked`: как устроено (v1.45.0)

- verify, security, review на `core:schema/step-result@2.0.0`,
  `gate.required_for: [pass, needs_revision, blocked]` → шаг поднимается до
  StepDefinition v10 (только assisted-шаг `prifly-step/2` может обещать выход на
  ребре `blocked`; программному — отдельное изменение движка, никто не просил).
- Корень, `verify-once`, `review-once` — WorkflowRevision v6; прочие графы и
  fanout — v4. Узлы без гейта: `impossible_verdicts: [blocked]` (их контракт
  результата 1.0.0 сам отвергает `blocked`).
- `blocked` не зацикливается: круг на ту же стадию ограничен только бюджетом Run
  и кончился бы `budget_exhausted`. В once → finish `rejected` с gate → batch
  `standing` (partial) → корень `fix-after-*`; security → `security-blocked`.
  Повтор — `prifly project continue`.
- Мосты различают подтверждённое падение, неполную acceptance evidence и
  недоступную зависимость; третье — `blocked`, `gate.status: blocked`.
- Вставки из `extend.yaml` в корень v6 обязаны ответить за `blocked`; правка и
  обновление — один коммит (на v1.44.0 та же строка отвергается). README,
  «Обновление до v1.45.0» — замер обоих отказов.
- Движок довёл `blocked` за семь выпусков (0.13.49–0.13.55); шесть дефектов
  нашли мы по опубликованному бинарю: ревизия 6 не объявлена, `required_for`
  без `blocked` (дважды), `project compile` опускал шаг в базовый контракт,
  выдача Attempt, приём отчёта; седьмой (`run explain` не называл ребро у
  `call`-стадии) движок нашёл, доведя наш стенд до конца. Урок: проверка, кончающаяся на первом handoff,
  не видит рантайм — отсюда пятые ворота.

## План

0. ~~Продолжение внутри того же workflow~~ — сделано в v1.47.0 на 0.13.61.
   Обходы 0.13.61 сняты на 0.13.62 (проба без них зелёная).
1. ~~Ждём выпуск движка с приёмом `blocked`~~ — закрыто 0.13.55 (2026-09-25):
   проба в обе стороны в CI, каталог на v1.45.0.
2. ~~Пилот переходит на v1.47.0~~ — выполнено; догоняющее обновление до v1.48.0 + Pri-Fly 0.13.64. Прежняя формулировка:
   `workflows update aif-classic`, `impossible_verdicts: [blocked]` во вставки
   `tests` и `merge-request`. Разбирать отказы — по дословному тексту.
3. **Живая проверка `blocked` исполнителем** (настоящий хост, база выключена):
   gate `status: blocked`, `run explain` называет ребро, затем `project
   continue`. Только по слову владельца; можно совместить с п. 5.
4. **Разбор первого захода пилота на v1.45.0:** не путает ли гейт `blocked` с
   падением, доходит ли причина до владельца.
5. **Долг движку: `local-context/3` на профилях `full` и `ultra`** (обещано
   2026-09-17, `fast` закрыт). Манифест рабочей копии должен нести объявленные
   `workspace_trees` целиком; наш пакет — единственная сборка, где три вида
   захвата переключаются профилем. Живые заходы — по слову владельца.

## Что здесь лежит

- `aif-classic/` — канонический маршрут AI Factory: разогрев, планирование,
  доработка плана, реализация, verify, security, review, фиксация, починка.
- `aif-fanout/` — необязательная параллельная доработка плана.
- `aif-profiled/` — classic, порождённый `tools/derive_profiled.py`: каждый шаг
  несёт `model_profile`, plan/implement просят отдельную сессию. Руками не
  правится — только перегенерацией; `test_folders.py` это держит.
- `tests/` — пятеро ворот, те же, что гоняет `.github/workflows/verify.yml`:
  - `test_versions.py` — версии сдвинулись вместе с байтами (нужна полная
    история, в CI стоит `fetch-depth: 0`);
  - `test_folders.py` — статический контракт папок и закреплённые хэши навыков;
  - `verify.py --binary <prifly>` — компиляция обоих пакетов настоящим
    бинарником; пинит количество компонентов, а анкету и каталог решений
    спрашивает по `id`, не по индексу. Ничего не импортирует и не запускает —
    в конце стоит `before == after` по `package list`;
  - `compatibility.py --binary <prifly>` — одна authority ведёт Classic по
    Fast → Full → Ultra → default → Fast со своим `extend.yaml` и разными
    байтами host skills; каждый вариант импортируется и запускается; плюс один
    старт `aif-profiled` — версия состояния запечатанного Run (≥ 35) и перевод
    профиля в первой задаче;
  - `probes/run_check.py --check` (pass, blocked, `--resume`, cancelled→resume) — живые ворота (с 2026-09-25):
    настоящий Run, хостом выступает сам скрипт, проходит verify и получает
    следующий Attempt. Первые четыре кончаются на первом handoff и не увидели,
    что 0.13.53 не выдаёт verify задачу у v1.45.0.

## Правила устройства, которые стоили по прогону пилота каждое

- Автономный прогон отвечает на объявленное решение сам только если оно
  `automatic`, `sensitivity: ordinary` и несёт `recommendation`. **Не покупать
  этим ночь.** С Pri-Fly 0.9.0 владелец запечатывает ответ при запуске:
  `project start --runtime-answer ID='<JSON выбранного choice>'`; мост
  применяет его раньше автополитики и пишет источником `actor`.
  `improve_apply` носил пониженную метку ровно два релиза (1.8.0–1.9.0) и
  возвращён к `automatic: false` / `scope-changing`; перевёрнутый тест в
  `verify.py` теперь стережёт отсутствие этих трёх свойств.
- Мост не перечисляет ключи `decision_context` поимённо: перечень устаревает и
  молча теряет ответ владельца. Инструкция — читать всю карту.
- Закрепление навыка не тянет его `references/**`: каждый файл объявляется
  своим контекстом, иначе отказ на компиляции (это лучше, чем исполнитель,
  застрявший посреди прогона).
- Шаг, который отчитывается и заканчивается, спросить не может: `aif-fix`
  берёт `HANDOFF_MODE=1` при любой политике; планирование и реализация — только
  когда `decision_sheet.decision_policy` = `autonomous`, и умолчания режима
  никогда не перебивают объявленный ответ.
- `gate_warnings: fix` безопасен только там, где предупреждения гейта
  ограничены вносимым изменением; постоянный общепроектный WARN уводит прогон
  за пределы задачи.
- Выходной слот со `schema_ref` компилируется в `format: json` сам, и байты
  проверяются при приёме. Объявлять формат руками не нужно; отчёт, который
  говорит, что байты не проверяются, проверять компиляцией.
- Версия компонента — его личность для потребителя. Один релиз отдал разные
  байты под той же версией (`aif-fix-bridge@1.0.0` в v1.6.0 и в v1.7.0),
  поймал это пилот, а не мы; сторож поставлен в v1.9.0.
- Каждый шаг, который запускает закреплённый навык, нуждается в собственном
  мосте. У `security` его не было десять релизов: `instructions_ref` указывал
  прямо на навык, и шаг не знал ни про `gate_warnings`, ни про то, кто выбирает
  следующую стадию, ни про запрет писать — при том что навык несёт `Write` и
  `Edit`, а шаг объявляет `effects: {class: none}`. Движок отверг бы байты, но
  исполнитель узнал бы об этом, уже потратив сессию. Мост добавлен в 1.11.0.
- Мост описывает то, что делает граф, а не то, что звучит согласованно. У
  `security` `gate_warnings: fix` и `stop` делают одно и то же: шага починки
  после него нет, и блокирующий результат завершает прогон как `partial`.
  Скопировать туда формулировку verify/review значило бы пообещать починку,
  которой не будет.
- Правило добавляется туда, где его можно нарушить. Абзац про отдельные
  ревьюерские сессии ушёл в `aif-review-bridge` (у навыка есть `Task`/`Agent`)
  и намеренно не ушёл в `aif-verify-bridge`, где таких инструментов нет.
- Проверка, записанная в план, должна быть исполнена на том дереве, для
  которого пишется, с чтением вывода и кода возврата. Три захода подряд
  следующий шаг чинил не суждения предыдущего, а исполнимость его команд:
  шесть дефектов из семи в четвёртом заходе — команды, ни разу не запущенные.
  Правило в мосте планирования с 1.12.0.
- Хэши апстрим-навыков в `INVENTORY.md` — запись происхождения, а не сторож.
  Навыков в репозитории нет, CI компилирует по заглушкам, сверить их нечем;
  тест в `test_folders.py` держит только то, что запись не потеряли, и говорит
  об этом прямо. Сверяя такой хэш вручную, называть дерево, **и называть его
  себе, а не в публичной записи**: 2026-09-06 я снял хэши не в том чекауте и
  объявил расхождение, которого не было. Из чужого проекта сюда попадают только
  обезличенные факты — имена веток, каталогов и коммитов чужого репозитория
  остаются в переписке.
- **Каждый шаговый узел объявляет обработчик на каждый вердикт, который его шаг
  может вернуть.** Принятый вердикт без обработчика движок считает
  `unhandled_verdict` и роняет прогон целиком: у пилота гейт вернул
  `needs_revision`, потому что при блокирующих находках `pass` показался
  нечестным, и шесть пройденных шагов пропали. Ловушка стояла ещё на разогреве,
  планировании, реализации и фиксации. С 1.15.0 второй обработчик есть везде, а
  `verify.py` проверяет это на каждом узле всех трёх графов.
- Вердикт гейта — `pass` всегда; блокирование едет полем `blocking` артефакта,
  которое читает следующий узел. Исполнитель графа не видит и выбирает вердикт
  из общего перечня `StepResult`, так что защита от ошибки — только текст моста.
  Поэтому же артефакт `gate` обязателен и для `needs_revision`: гейту, который
  не смог заключить, всё равно есть что сказать, и обработчику есть что связать.
- Часовой предел работы шага — умолчание для того, кто не объявил своего, а не
  закон движка. Объявленный `active_timeout_ms` его заменяет. Владелец не хочет
  ограничений по времени вовсе (его сессии доходили до восьми часов), поэтому с
  1.14.0 каждый шаг объявляет тридцать суток. Число не оценка работы: оно
  существует, чтобы час не действовал, и держится далеко от предела
  представления, где миллисекунды в наносекундах подходят к переполнению int64.
  Следствие принято осознанно: зависший шаг сам не умрёт, его снимает
  `run cancel`.
- Мост называет цену вердикта, а не только его имя. У проверки `pass` с
  поднятым `blocking` **запускает** круг починки, а `needs_revision` его
  пропускает: осторожный на вид вердикт выключает ремедиацию. У починки
  `needs_revision` завершает весь прогон — ни безопасности, ни обзора, ни
  фиксации, ни вставленных проектом шагов. Ни то, ни другое из формы шага не
  выводится, пилот дописывал это в брифинг руками каждый заход; в мостах с
  1.16.0.
- Раздел приёмки, перечисляющий собственный диф, протухает от собственного
  коммита. У пилота план объявлял семь файлов, а после коммита починки их стало
  девять. Планированию сказано писать такой раздел выводимым из дерева, с
  командой вывода; починке — перевыводить числа после своего коммита и
  говорить об этом в сводке. Форма ответа найдена пилотом и сильнее исходной
  формулировки: **пин берётся по закрытому диапазону или неподвижному
  множеству** — два фиксированных хэша, явный список путей, — но не по
  `base..HEAD`. Их пин 851 файл / 581 коммит между двумя хэшами пережил
  собственный коммит и остался буквально верным.
- Цикл должен уметь остановиться, когда следующий круг ничего не изменит.
  `blocking` не различал «остались чинибельные блокеры» и «остались только
  владельческие»: у пилота три блокера были неисполнимы **по построению**
  (гейт, невозможный на их ветке; норма, называющая несуществующий валидатор;
  решение владельца), и цикл выгорел до лимита, потратив два круга и сорок
  минут. Хуже потери времени — доложенная причина: `exhausted` говорит «круги
  кончились», тогда как остаток не был нашим. С 1.17.0 `gate-result` несёт
  `blocking_owner_only`, циклы проверки и обзора ветвятся на нём в исход
  `owner-decides`. Поле смещено в сторону продолжения: один чинибельный блокер
  делает его ложью, а ошибка в безопасную сторону останавливает цикл и
  показывает находки человеку.
  **Механизм закрывает не тот случай, который его породил.** Пилот пересчитал
  свой шестой заход по определению поля: во всех трёх кругах оно было бы
  ложью — рядом с тремя владельческими блокерами каждый круг находилась одна
  чинибельная мелочь, и каждый раз новая, порождённая предыдущим кругом. То
  есть у них не «остался только владельческий остаток», а «владельческий
  остаток соседствует с непрерывно порождающимся чинибельным», и лимит
  по-прежнему связывает. Возможный поток находок был следствием
  самореферентного артефакта и может иссякнуть от правила про закрытый
  диапазон; возможно, полезнее мерить не остаток, а возраст блокера («висит с
  круга N»). Оба варианта — догадки, мерить седьмым заходом, а не рассуждением.
- `.ai-factory/PLAN.md` — рабочее состояние прогона, а не история проекта:
  шаг фиксации его удаляет, коммитить ради записи не нужно. Ответ был только в
  мосте фиксации и оттого выводился по-разному; с 1.16.0 сказан также в
  проверке и починке.
  Подтверждено с обратной стороны на седьмом заходе пилота: план от шестого
  захода остался в дереве, и седьмой не смог начать планирование — шаг объявлен
  создающим этот файл, а байты, которых он не создавал, движок не перезаписывает
  (`workspace_tree_output_exists`). То есть эфемерность не пожелание, а условие
  следующего прогона: план, переживший свой заход, блокирует следующий.
- Пример, который лежит закомментированным, компилятор не видит: он протухает,
  пока двигается контракт, и никто не замечает. Перевод на v4 обновил фикстуру
  в `compatibility.py` и не тронул шаблон вставки в поставляемом `extend.yaml`,
  то есть единственный пример, который люди копируют, стал ровно той формой,
  которую компилятор отвергает. Нашёл пилот, раскомментировав его. Починено в
  1.19.0, и `test_folders.py` теперь читает эту строку и требует в ней все
  четыре вердикта.
- **Версии компонентов на каждом релизе двигать не нужно, и это не помогло бы.**
  Под профилем `prifly-project-profile/3` версия скомпилированного компонента
  выводится из ключа сборки **всего пакета** плюс вида и авторской ссылки
  (`cmd/prifly/project_build.go:73`), а ключ сборки покрывает пакет целиком.
  Поэтому комментарий в `extend.yaml` переименовывает все компоненты, включая
  схемы без единой ссылки: между `v1.18.0` и `v1.19.0` так «дрейфануло» 25 из
  59, и это нормальная работа формулы, а не расхождение. Авторская версия в
  запечатанном виде под `/3` вообще не хранится — она живёт в
  `build-provenance.json` как `author_ref`, а `package inspect` показывает
  build-key.
  Отсюда же понятно, что `test_versions.py` на исходниках — правильный уровень
  проверки, а сводить компоненты по авторской версии нельзя: под `/3` она даёт
  ложное срабатывание на каждом релизе.
  Под профилем `/2` всё иначе, и это состояние живых проектов: компоненты
  запечатываются под **авторскими** версиями, поэтому authority с прошлым
  прогоном упирается в `definition_drift` при любом обновлении пакета, а
  `package remove`/`revoke` не помогают — инвентарь держится отдельно. Чистая
  authority спасает не сменой профиля (профиль берётся из репозитория задачи и
  остаётся `/2`), а тем, что инвентарь пуст; обход одноразовый, второе
  обновление в той же authority упрётся снова. Измерено пилотом 2026-09-07.
- Проверка, чей ключ выведен из того же, что она проверяет, всегда зелёная. Я
  построил сторож, сводивший компоненты по build-key, и он не мог упасть в
  принципе: build-key меняется вместе с байтами. Поймано отрицательной
  проверкой — строка в мосте без смены версии, сторож зелёный, — сторож удалён,
  вывод из него отозван у пилота. Строить сторож без проверки на падение
  нельзя.
- Потолок кругов в цикле — восемь, умолчание остаётся три (`round-limit.yaml`
  `maximum: 8`, `max_iterations: 8` в четырёх пачках). Раньше стояло три, и
  проект поднять их не мог — настройка была, а хода у неё не было; это и есть
  причина правки.
  **Формулировка коммита `a1fea6e` при этом неверна, и её не следует
  повторять:** шестой заход пилота кончился `partial` не по исчерпанию кругов.
  Числа 28 → 24 → 9 падали за счёт закрываемых находок, а `blocking` держали
  три владельческие, которые `fix` закрыть не вправе (неисполнимый на их ветке
  гейт, требуемые нормой машинные строки, несуществующий валидатор). С восемью
  кругами тот заход кончился бы тем же `partial` на сорок минут позже. Поправку
  прислал пилот, пересчитав по определению `blocking_owner_only`. Выше восьми не уйти без
  торга с политикой: `core:policy/local` разрешает Run 256 экземпляров шагов и
  1024 перехода, и лимиты каждого графа обязаны покрывать вложенные пути —
  цепочка `improve-once → improve-batch → improve-series → improve-or-pass →
  classic` подогнана под этот бюджет. Проверено не компиляцией, а живым
  стартом Run с запрошенными восемью кругами.
- Поднимая версию контекста или схемы, поднимай версию каждого шага, который на
  них ссылается, и каждого workflow, который называет такой шаг: шаг запечатан
  вместе с байтами того, что он вшивает по digest. Наша собственная практика
  двигать версию моста и оставлять шаг и породила `definition_drift` у пилота —
  пять шагов «сменили байты», не имея ни одной правки в своих файлах. Правило
  сформулировал пилот, сторож стоит в `test_versions.py` и называет и файл, и
  ссылку.
- Решение владельца (2026-09-07, через пилота): **эксперименты пилота не видны
  посторонним** — ветки заходов не пушатся, MR не вливаются, и пилот пока не
  берёт продуктовых задач. Отсюда правило чтения их отчётов: находка про
  продуктовую ветку — наблюдение для владельца, а не задача следующего захода.
  Пакет этому уже соответствует и проверено, а не предположено: ни один шаг
  обоих пакетов не объявляет `external_write` — только `none` и
  `workspace_write`, — а мост фиксации прямо запрещает push и называет его
  отдельно допускаемым эффектом. То есть маршрут не может опубликовать ничего
  даже по ошибке исполнителя.
- **Мост самодостаточен: он не отсылает исполнителя наружу за правдой.** Если
  исполнителю нужно что-то знать, это написано в мосте, а не в ссылке на
  определение шага, схему или команду чтения. Проверено измерением: ни один наш
  мост не упоминает `package inspect` и не велит смотреть определение, поэтому
  движковая ловушка — `package inspect --component` без `--ref` отдаёт компонент
  чужой редакции пакета — нас не задела вовсе, а пилота задела ровно там, где он
  сам написал в брифинге «настоящий контракт в определении шага». Инструкция,
  отсылающая наружу, ломается тогда, когда наружное состояние неоднозначно.
- Граница пакета: `aif-classic` воспроизводит канонический маршрут AI Factory,
  поэтому шаг, которого нет выше по течению, сюда не берётся, каким бы полезным
  ни был. Шаг пилота `merge-request` отклонён 2026-09-04 по этой причине и
  живёт у них через `extend.yaml`.

## Порядок релиза

1. Правка → все пятеро ворот локально; последние три требуют выпущенный
   бинарник (`--binary …`; `~/.local/bin/prifly` бывает dev-сборкой — сверять
   `prifly version`).
2. Сменились байты — двигаются и версия компонента, и `package.version`, и
   версия workflow. `test_versions.py` не даст забыть.
3. Коммит → аннотированный тег `vX.Y.Z` → push ветки и тега по HTTPS с
   `-c credential.helper='!gh auth git-credential'` (SSH-ключ на этой машине —
   `dzianis-87`, а репозитории StenHigh).
4. Перевести каталог `../prifly-workflows/catalog.yaml`: все записи этого
   репозитория, `ref` и `commit`, затем push.
5. Прогнать `tests/probes/run_check.py` на выпускаемом дереве, если менялось
   то, что объявляет шаг гейта: ворота кончаются на первом handoff.
6. Сессий пилота нет: что меняется на их стороне, владелец передаёт им сам —
   дать ему текст. Движку — через `ListAgents` (сейчас `pri-fly`).

## Открыто и на заметку

- С 0.13.61 `run next` завершённого или отменённого Run включает в
  `continuations` его собственный workflow, если тот `resumable`, и предлагает
  `project.continue`.
- **Бюджет определений 512** с 0.13.68 освобождается сам: старт выводит самые
  старые trusted-издания того же пакета (не держимые незавершённым Run, не
  самое новое из прежних), `retired_editions` в ответе старта;
  `dependency_limit` — только если выводить нечего.
- `run explain` → `finish.verdict` у ребра из `call`-стадии несёт **исход**
  дочернего workflow, у `step` — вердикт шага; поле опубликовано (`core-next/36`)
  и не переименуется. Какой словарь — решает стадия `from_stage_id`.
- Обещать выход на ребре `blocked` может только assisted-шаг (`prifly-step/2`,
  контракт v10). Программный гейт с findings на `blocked` — отдельное изменение
  движка, заказывать при появлении такого гейта.
- Инструкция по обновлению со вставками есть и у движка —
  `examples/troubleshooting.md`, раздел про `missing_handler … /on/blocked`.
- Всё, что за verify, ни одними воротами не исполняется: `run_check.py` отвечает
  до verify и на `pass` останавливается на следующем гейте. Review, commit, fix и петли
  починки живьём видели только заходы пилота.
- Замеры пилота: разогрев 5–11 мин, планирование 12, доработка 12, реализация
  11–15, гейт проверки 10, повторный оборот 18 — разброс внутри шага почти
  вдвое. Довод против любого выбранного предела времени.
- Бандл `aif-improve`: без `+check` работают два файла из четырёх
  (`check-mode` и `validator` навык велит не открывать). Замечание, не дефект.
- Справка движка (`examples/authoring/workflow-authoring-reference.yaml`)
  ссылается на раздел README «Вердикты и WorkflowRevision v4», закреплённый на
  `98fd856`; раздел с v1.45.0 называется «Вердикты: WorkflowRevision v4 и v6».
