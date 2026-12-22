# NovoDwarf.OpenWRT.Packages

Подписанный APK-репозиторий для OpenWrt 25.12.x. Пакеты: `dnsbridge` и `luci-app-dnsbridge` (LuCI устанавливает адаптер как зависимость).

```sh
wget -O /tmp/novodwarf-setup.sh https://novodwarf.github.io/NovoDwarf.OpenWRT.Packages/setup.sh
sh /tmp/novodwarf-setup.sh
apk add luci-app-dnsbridge
```

Проверьте скрипт перед выполнением от root. Он определяет серию OpenWrt и архитектуру, проверяет ключ и подпись индекса, добавляет отдельный источник `/etc/apk/repositories.d/novodwarf.list`. Повторный запуск безопасен. Другие версии OpenWrt не поддерживаются.

Старый feed в `/etc/apk/repositories.d/community-openwrt.list` является конфликтом. Остановите и удалите прежние пакеты DNSBridge, сохраните настройки, удалите старую запись источника самостоятельно, затем установите новые пакеты. Автоматической миграции нет.

```sh
apk update && apk upgrade dnsbridge luci-app-dnsbridge
apk del luci-app-dnsbridge dnsbridge
```

Для отключения источника удалите `novodwarf.list` и, если больше не нужен, ключ `/etc/apk/keys/novodwarf.pem`. Требуются установленные совместимые `steer-core` и `nftables`. DNS/firewall установщик не изменяет.

- [Сборка](Docs/Build.md)
- [Формат архивов](Docs/Bundle.md)
- [Проверка](Tests/README.md)
- [Публикация](Docs/Release.md)

[MIT](LICENSE)
