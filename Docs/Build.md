# Сборка feed

Python 3.10+, Docker Linux. Репозитории `DnsBridge` и `NovoDwarf.OpenWRT.Packages` должны быть соседними, если собираете локально.

```sh
python ../DnsBridge/openwrt/bundle.py
python feed.py tools
python feed.py keys
python feed.py build --url https://example.invalid/NovoDwarf.OpenWRT.Packages
```

`out/site/`: APK и подписанные packages.adb в `releases/packages-25.12/<arch>/novodwarf/`, публичный `keys/feed.pem`, setup.sh и SHA256SUMS. Сборщик проверяет хеши и состав каталога. Для другого проекта обновите catalog.json; версии его архивов должны совпадать.

Используйте тестовые ключи для локальной сборки. [Публикация](Release.md).
