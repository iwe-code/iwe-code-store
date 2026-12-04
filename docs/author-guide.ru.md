# Как опубликовать пакет в магазине QIWE Code

[English](author-guide.md) · [О магазине](../README.md)

Храните исходники и файлы выпусков в своём публичном репозитории GitHub.
В магазин отправьте запись JSON со ссылкой на конкретный файл выпуска.
После публикации пользователи смогут найти пакет в разделе **Настройки → Магазин**.

## Выберите формат

| Что вы создали | Что распространять | Рабочий пример |
| --- | --- | --- |
| Цвета, шрифты, значки или оформление редактора | Файл темы JSON со светлым и тёмным вариантами | [Тема «Прилив»](https://github.com/qiwe-code/qiwe-code-packages/tree/main/packages/iwe-tide) |
| Панель с кнопками или действиями | Исполняемый модуль, который поддерживает протокол QIWE Code | [Исходный код счётчика](https://github.com/qiwe-code/qiwe-code-packages/tree/main/crates/counter) |
| Автодополнение, поиск определений, диагностику или поддержку фреймворка | Языковой профиль и при необходимости исполняемый адаптер | [Профиль Vue](https://github.com/qiwe-code/qiwe-code-packages/blob/main/packages/vue/language.json) |
| Обычное приложение, библиотеку, шаблон или учебный проект | Репозиторий или выпуск GitHub | [Пример проекта Vue](https://github.com/qiwe-code/qiwe-code-packages/tree/main/tests/projects/vue) |

Для обычного проекта поделитесь ссылкой на репозиторий. Пользователь клонирует проект и открывает его папку в QIWE Code.
Если нужна интеграция с редактором, оформите панель или языковую поддержку отдельным пакетом.
Для установки через магазин нужен файл пакета.

Команды используют оболочку POSIX. В Windows их можно выполнить через Git Bash.

## Подготовьте пакет

Выберите уникальный идентификатор строчными латинскими буквами и версию пакета, например `1.0.0`.
Сохраняйте идентификатор при обновлениях. Укажите минимальную версию редактора, автора, лицензию и переводы на три языка.
В официальных примерах эти сведения лежат в `packages/<id>/release.json`. [Метаданные «Прилива»](https://github.com/qiwe-code/qiwe-code-packages/blob/main/packages/iwe-tide/release.json)

**Тема.** Скопируйте `theme.json` из «Прилива» в свой репозиторий. Укажите собственные `id`, имя `name`, светлую и тёмную палитры.
Сохраните `version: 1` в файле темы. Это версия формата. Версию пакета укажите в записи выпуска.
Импортируйте файл через **Настройки → Общие → Импортировать тему**. Проверьте оба варианта оформления.
Прикрепите этот JSON к выпуску. Размер файла ограничен 256 КиБ. [Формат темы](https://github.com/qiwe-code/qiwe-code/blob/main/docs/themes.md)

Для темы `my-theme` версии `1.0.0` подготовьте файл в своём репозитории.

```sh
mkdir -p dist
cp theme.json dist/my-theme-1.0.0.json
```

**Модуль.** Реализуйте протокол версии 1. Счётчик читает JSON построчно со стандартного ввода и отправляет изменения панели в стандартный вывод.
Соберите программу для каждой заявленной платформы. Подготовьте архив tar со сжатием gzip и следующими путями.

```text
manifest.json
binaries/<target>/<executable>
```

В манифесте укажите `api: 1`, идентификатор, версию пакета и минимальную версию редактора.
Добавьте переводы названия и описания, положение панели и разрешения.
В объекте `entry` сопоставьте каждой платформе имя программы. Для Windows указывайте имя с расширением `.exe`.
Перечислите разрешения, которые использует модуль. Проверьте действия панели, отключение, повторное включение и удаление.
Полный манифест и примеры сообщений доступны в руководстве разработчика. [Протокол модулей](https://qiwe-code.ru/docs/module-development/)

**Языковой пакет.** Создайте профиль для внешнего языкового сервера или добавьте исполняемый адаптер.
Подписанный архив содержит `manifest.json` и `assets/language.json`.
Укажите одинаковые идентификаторы и версии в обоих файлах. В манифесте также укажите `minAppVersion`.
Профиль использует `schema: 1`. В `routes` перечислите расширения файлов, идентификаторы языков, сервер и его аргументы.
У профиля внешнего сервера объект `entry` в манифесте может быть пустым.
Для встроенного адаптера положите программу в `binaries/<target>/<executable>` и перечислите платформы в `entry`.
Проверьте пакет с настоящим сервером в проекте с установленными зависимостями.
В примере Vue откройте `src/App.vue`. Перейдите к определению `UserCard` через ⌘B на macOS или Ctrl+B на Windows и Linux.
Опишите необходимые версии инструментов и порядок установки. [Проект Vue](https://github.com/qiwe-code/qiwe-code-packages/tree/main/tests/projects/vue) · [Версии инструментов](https://github.com/qiwe-code/qiwe-code-packages/blob/main/TOOLS.md) · [Формат архива](https://github.com/qiwe-code/qiwe-code/blob/main/docs/package-store.md)

### Соберите примеры локально

Клонируйте официальные примеры через Git. Выполните команды из корня репозитория. Нужен Python 3.11 или новее. [Официальные пакеты](https://github.com/qiwe-code/qiwe-code-packages)
Пример с исполняемым модулем использует Rust и Mac с Apple Silicon. Для другой системы выберите соответствующую платформу и компилятор.

```sh
python3 tools/package.py qiwe-tide
python3 tools/package.py vue --unsigned
cargo build --workspace --release --locked
python3 tools/assemble.py macos-aarch64 target/release
python3 tools/package.py qiwe-counter --target macos-aarch64 --unsigned
```

Сборщик принимает `qiwe-tide` и `qiwe-counter` как дополнительные имена существующих пакетов.

Для «Прилива» команда создаст `dist/qiwe-tide-0.1.1.json` и `dist/iwe-tide-v0.1.1.catalog.json`.
Для локальной разработки команда с `--unsigned` создаст архивы `.unsigned` без записей каталога.
Официальные выпуски содержат подписанные архивы и записи каталога. [Счётчик 0.1.0](https://github.com/qiwe-code/qiwe-code-packages/releases/tag/iwe-counter-v0.1.0) · [Vue 0.1.0](https://github.com/qiwe-code/qiwe-code-packages/releases/tag/vue-v0.1.0)
Сборщик примеров использует конкретные имена программ для счётчика и адаптера фреймворков.
Если у вашей программы другое имя, настройте сборку и упаковку в своём репозитории. [Сборщик примеров](https://github.com/qiwe-code/qiwe-code-packages/blob/main/tools/package.py)

### Упакуйте собственную программу или языковой профиль

Создайте `stage/manifest.json` с метаданными пакета. Поместите собранные программы или языковой профиль в `stage/`.
Примеры предполагают, что вы уже подготовили перечисленные файлы. Выберите команду для вашего типа пакета.
Для модуля под Apple Silicon укажите в манифесте `entry` со значением `{"macos-aarch64":"my-panel"}`.
Для других платформ добавьте в тот же архив программы и соответствующие записи манифеста.

```sh
mkdir -p dist
tar -czf dist/my-panel-1.0.0.qiwe-module.unsigned -C stage manifest.json binaries/macos-aarch64/my-panel
```

У переносимого профиля укажите пустой `entry`. Поместите профиль в `stage/assets/language.json`.
Скрипт подписи добавит хеши файлов и подпись.

```sh
mkdir -p dist
tar -czf dist/my-language-1.0.0.qiwe-language.unsigned -C stage manifest.json assets/language.json
```

## Получите подпись QIWE Code

Каждый модуль и языковой пакет требует доверенную подпись QIWE Code Ed25519. Это требование распространяется на профили без исполняемых файлов.
Передайте сопровождающим ссылку на коммит, команды сборки, разрешения, платформы и архив для проверки.
Обсуждение можно начать в репозитории магазина. Ключ подписи требуется только сопровождающему. [Обсуждение с сопровождающими](https://github.com/qiwe-code/qiwe-code-store/issues)

Сопровождающий запускает скрипт из выпуска редактора v1.6.8 или более поздней проверенной версии в защищённой среде подписи.
В примере `../qiwe` содержит исходники редактора с проверенным тегом версии.
В новых подписанных пакетах и записях каталога укажите `minAppVersion` со значением `1.6.8` или выше.
Например, эта команда создаёт отдельный подписанный файл из архива счётчика.

```sh
python3 ../qiwe/.github/scripts/sign-module.py dist/qiwe-counter-0.1.0.qiwe-module.unsigned \
  --out dist/qiwe-counter-0.1.0.qiwe-module
```

Скрипт версии v1.6.8 читает `IWE_MODULE_SIGNING_KEY` и сверяет открытый ключ с `assets/module-release-public-key.bin`.
Скрипт записывает подпись в `manifest.sig`. QIWE Code сохраняет `assets/module-public-key.bin` для пакетов с прежней подписью.
Он подписывает манифест, включая хеши SHA-256 файлов внутри архива. Для языковых пакетов используется тот же скрипт.
Для официальных пакетов защищённый процесс готовит подписанный архив и запись каталога вместе.
Для проверки берите открытый ключ из доверенного выпуска редактора. [Открытый ключ v1.6.8](https://github.com/qiwe-code/qiwe-code/blob/v1.6.8/assets/module-release-public-key.bin) · [Скрипт подписи v1.6.8](https://github.com/qiwe-code/qiwe-code/blob/v1.6.8/.github/scripts/sign-module.py) · [Процесс выпуска](https://github.com/qiwe-code/qiwe-code-packages/blob/main/.github/workflows/packages.yml)

Откройте **Настройки → Модули → Установить из файла** и выберите подписанный архив.

## Создайте выпуск GitHub с тегом версии

Выполняйте пример из своего репозитория пакета. Подставьте адрес репозитория, идентификатор, версию и расширение.
Положите финальный файл темы или подписанный архив по пути `ASSET`.
Зафиксируйте соответствующий исходный код в Git до создания тега.

```sh
REPOSITORY=OWNER/REPO
PACKAGE_ID=my-theme
VERSION=1.0.0
TAG="${PACKAGE_ID}-v${VERSION}"
ASSET="dist/${PACKAGE_ID}-${VERSION}.json"

git tag "$TAG"
git push origin "$TAG"
gh release create "$TAG" "$ASSET" --repo "$REPOSITORY" --verify-tag \
  --title "$PACKAGE_ID $VERSION" --generate-notes
```

Для общего каталога используйте расширение `.json`, `.qiwe-module` или `.qiwe-language`.
Выпущенные версии редактора проверяют адреса всех пакетов перед показом каталога.
Вычисляйте хеш SHA-256 по окончательному файлу **после подписи**.
Для проверки публичной копии скачайте файл в новую папку и сравните его с исходным.

```sh
VERIFY_DIR=$(mktemp -d)
gh release download "$TAG" --repo "$REPOSITORY" --pattern "${ASSET##*/}" --dir "$VERIFY_DIR"
cmp "$ASSET" "$VERIFY_DIR/${ASSET##*/}"
```

## Сформируйте запись магазина

Если сборщик создал `<тег>.catalog.json`, возьмите готовую запись.
Иначе создайте свой `release.json` по примеру метаданных выше.
Следующая команда добавляет адрес выпуска, список платформ и SHA-256 файла.
В примере `PLATFORMS=all` подходит для переносимой темы. Для исполняемого пакета перечислите платформы через запятую.

```sh
PLATFORMS=all
python3 - "$REPOSITORY" "$TAG" "$ASSET" "$PLATFORMS" <<'PY'
import hashlib, json, sys
from pathlib import Path

repo, tag, asset_name, platforms = sys.argv[1:]
asset = Path(asset_name)
record = json.loads(Path("release.json").read_text(encoding="utf-8"))
source = f"https://github.com/{repo}"
record.update(source=source, url=f"{source}/releases/download/{tag}/{asset.name}",
              platforms=platforms.split(","), sha256=hashlib.sha256(asset.read_bytes()).hexdigest())
output = asset.parent / f"{tag}.catalog.json"
output.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(output, record["sha256"])
PY
```

| Поля записи | Что указать |
| --- | --- |
| `id`, `kind` | Идентификатор начинается со строчной латинской буквы. Допустимы строчные латинские буквы, цифры и дефис. Предел — 64 символа. Тип — `theme`, `module` или `language`. |
| `name`, `description` | В каждом поле нужны тексты на `en`, `ru` и `es`. |
| `author`, `license`, `source` | Автор, лицензия и адрес HTTPS публичного репозитория GitHub с выпуском. |
| `version`, `minAppVersion` | Точные семантические версии пакета и первого совместимого редактора соответственно. |
| `url`, `sha256` | Адрес файла в выпуске с тегом и SHA-256 из 64 строчных шестнадцатеричных символов. |
| `platforms` | `["all"]` для переносимого пакета. Иначе перечислите платформы, которые поддерживает этот файл. |
| `dependencies` | Пустой объект `{}` или идентификаторы пакетов магазина с точными версиями. Пример для Vue — `{"typescript":"0.1.0"}`. |
| `detect` | Необязательное поле языкового пакета. `rootFiles`, `requiresPackages` и `extensions` помогают предлагать пакет при открытии проекта. |

В поле `requiresPackages` укажите зависимость проекта, например `typescript`, `@angular/core` или `symfony/framework-bundle`.

Зависимость Vue в магазине устанавливает пакет TypeScript.
Совместимый сервер Vue и библиотеки проекта пользователь устанавливает отдельно.
Каждая зависимость должна поддерживать все платформы зависимого пакета.
Валидатор отклоняет отсутствующие зависимости, несовместимые версии, циклы и повторяющиеся идентификаторы.
Список допустимых платформ есть в валидаторе. [Метаданные Vue](https://github.com/qiwe-code/qiwe-code-packages/blob/main/packages/vue/release.json) · [Валидатор](../scripts/catalog.py) · [Запись «Прилива»](../entries/iwe-tide.json)

## Проверьте запись и отправьте запрос на включение

Создайте собственную копию магазина через Fork на GitHub. В локальном репозитории **вашей копии магазина** создайте ветку.
Скопируйте запись под именем `entries/<id>.json`. В следующей команде укажите абсолютный путь к вашему репозиторию пакета.

```sh
SOURCE_DIR=/absolute/path/to/your-package
git switch -c "package-${PACKAGE_ID}-${VERSION}"
cp "$SOURCE_DIR/dist/$TAG.catalog.json" "entries/$PACKAGE_ID.json"
python3 -m unittest discover -s scripts -v
python3 scripts/catalog.py
python3 scripts/catalog.py --verify-assets
git add "entries/$PACKAGE_ID.json"
git commit -m "Publish $PACKAGE_ID $VERSION"
git push -u origin HEAD
gh pr create --repo qiwe-code/qiwe-code-store --base main --web
```

При открытии нового терминала задайте переменные ещё раз. Приложите к запросу ссылку на выпуск, поддерживаемые системы и результаты проверки.
Сетевая проверка скачивает все файлы каталога и проверяет размеры и хеши. QIWE Code проверяет подпись при установке.
Проверьте финальный файл в совместимой версии редактора.
После слияния процесс Catalog проверяет записи и публикует их через GitHub Pages.
Обновите каталог в разделе **Настройки → Магазин**, установите пакет и проверьте его работу. [Процесс Catalog](https://github.com/qiwe-code/qiwe-code-store/actions/workflows/catalog.yml) · [Публичный каталог](https://qiwe-code.github.io/qiwe-code-store/catalog.json)

## Обновите опубликованный пакет

Сохраните идентификатор пакета. Увеличьте версию и обновите соответствующие поля в манифесте и профиле.
Создайте новый выпуск с новым тегом, приложите новый файл и вычислите его SHA-256.
Замените ту же запись `entries/<id>.json`. В этом же запросе обновите записи, которые требуют предыдущую версию зависимости.
Укажите совместимую версию редактора и платформы. Оставьте файлы предыдущих выпусков доступными.
После публикации каталога проверьте кнопку **Обновить** на установленной предыдущей версии пакета. [Пример обновления «Прилива»](https://github.com/qiwe-code/qiwe-code-store/commit/dd63003)
