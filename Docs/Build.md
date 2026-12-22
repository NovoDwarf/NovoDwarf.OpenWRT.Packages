# Локальная сборка

Требуются Python 3.10+, Docker с Linux-контейнерами и собранные архивы проектов. Каталоги `NovoDwarf.OpenWRT.Packages` и `DnsBridge` должны быть соседними.

```sh
python ../DnsBridge/openwrt/bundle.py
python feed.py tools
python feed.py keys
python feed.py build --url https://example.invalid/NovoDwarf.OpenWRT.Packages
```

Ключи создаются один раз; команда отказывается перезаписывать имеющиеся. По умолчанию используется Docker volume `openwrt-feed-dev-keys`. Для тестов используйте отдельное имя через `--keys`.

Результат `out/site`:
- `releases/packages-25.12/<arch>/novodwarf/`: APK и подписанный `packages.adb`;
- `keys/feed.pem`: публичный ключ;
- `setup.sh`, `SHA256SUMS`.

Сборщик проверяет контрольные суммы и состав каталога перед заменой. Чужие файлы, ссылки и старое дерево feed v1 не заменяются. При переходе со старого формата выберите новый `--output out/site-v2`; старые файлы сохранятся. Если замена не удалась, резервная копия находится в `.feed-backup-*/previous`.

Для нового проекта добавьте имя пакета и GitHub-репозиторий в `catalog.json`; дополнительный архив задаётся полями `project` и `asset`. Версии из разных архивов одного проекта должны совпадать.
