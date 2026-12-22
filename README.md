# NovoDwarf.OpenWRT.Packages

Общий репозиторий подписанных пакетов для OpenWrt. Сборщик формирует подписанный фид из [каталога](catalog.json). По умолчанию он доступен в артефакте Actions `openwrt-feed`. Публикация через GitHub Pages включается [отдельно](Docs/Release.md). Один адрес используется для всех программ, пакетных менеджеров и процессоров. Исходники приложений, сборка бинарников и версии остаются в проектах приложений. Закрытые ключи доступны только сборщику репозитория.

## Подключить на роутере

| Пакет | Назначение |
|---|---|
| `steer-dnsbridge` | Адаптер между Technitium DNS Server и Steer |
| `luci-app-steer-dnsbridge` | Мастер **Службы → Steer DNS Bridge** и управление адаптером |

Команды ниже устанавливают адаптер. Для установки с интерфейсом замените имя пакета во второй команде на `luci-app-steer-dnsbridge`. Он подтянет адаптер как зависимость.

Команды с github.io работают только после включения Pages. Для другого владельца или домена замените адрес сайта на значение FEED_URL. Выполняйте от root только с доверенного сайта. Начальный скрипт и отпечатки ключей загружаются с этого сайта, поэтому проверка HTTPS обязательна. Скрипт можно предварительно скачать и проверить.

OpenWrt с APK

```sh
wget -qO /tmp/community-setup.sh https://novodwarf.github.io/NovoDwarf.OpenWRT.Packages/setup.sh && sh /tmp/community-setup.sh
apk add steer-dnsbridge
```

OpenWrt с OPKG

```sh
wget -qO /tmp/community-setup.sh https://novodwarf.github.io/NovoDwarf.OpenWRT.Packages/setup.sh && sh /tmp/community-setup.sh
opkg install steer-dnsbridge
```

Первую строку выполняют один раз. Для следующего приложения достаточно второй строки с другим именем. Установщик выбирает архитектуру из /etc/apk/arch или DISTRIB_ARCH, проверяет ключ и подпись индекса, добавляет отдельный файл источника и обновляет списки. При несовпадении существующего ключа или адреса завершает работу. При ошибке обновления убирает только добавленные им файлы.

Steer-DnsBridge требует доступные steer-core и nftables. Сам Steer здесь не распространяется. Если его нет среди установленных пакетов или подключённых источников, сначала установите совместимый Steer. Запуск адаптера и подключение приложения Technitium выполняются отдельно. Установка не меняет DNS, firewall или маршруты.

| Операция | APK | OPKG |
|---|---|---|
| Обновить программу | `apk update && apk upgrade steer-dnsbridge` | `opkg update && opkg upgrade steer-dnsbridge` |
| Удалить программу | `apk del steer-dnsbridge` | `opkg remove steer-dnsbridge` |
| Отключить источник | удалить /etc/apk/repositories.d/community-openwrt.list | удалить /etc/opkg/community-openwrt.conf |

Если установлен LuCI, обновляйте оба пакета вместе. При удалении сначала уберите интерфейс. После отключения источника обновите списки. Если ключ больше нигде не используется, уберите /etc/apk/keys/community-openwrt.pem либо файл /etc/opkg/keys с именем из keys/opkg-id. Удаление пакета сохраняет пользовательские секреты и конфигурацию.

## Для разработчиков

- [Сборка локального репозитория и подключение проекта](Docs/Build.md)
- [Формат архивов, манифест и зависимости](Docs/Bundle.md)
- [Проверка установки через APK и OPKG](Tests/README.md)
- [Ключи подписи и публикация через GitHub Pages](Docs/Release.md)

## Проект

[Лицензия MIT](LICENSE)
