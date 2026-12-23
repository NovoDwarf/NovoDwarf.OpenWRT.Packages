# NovoDwarf.OpenWRT.Packages

Подписанный APK-репозиторий для **OpenWrt 25.12.x**. Пакеты: `dnsbridge` и `luci-app-dnsbridge`.

## Установка

Нужны Steer RealIP (`steer-core`) и nftables.

```sh
wget -O /tmp/novodwarf-setup.sh https://novodwarf.github.io/NovoDwarf.OpenWRT.Packages/setup.sh
sh /tmp/novodwarf-setup.sh
apk add luci-app-dnsbridge
```

Скрипт добавляет подписанный feed для архитектуры роутера и обновляет индекс. Откройте **Службы → DNSBridge** в LuCI по HTTPS.

## Обновление

```sh
apk update
apk add --upgrade dnsbridge luci-app-dnsbridge
```

Другие версии OpenWrt не поддерживаются. Скрипт не меняет DNS и firewall.

[Сборка](Docs/Build.md) · [Формат пакета](Docs/Bundle.md) · [Релиз](Docs/Release.md) · [Тесты](Tests/README.md)

[MIT](LICENSE)
