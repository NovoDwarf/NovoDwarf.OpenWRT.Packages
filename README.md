# NovoDwarf.OpenWRT.Packages

Подписанный репозиторий APK-пакетов для OpenWrt 25.12.x.

## Подключение

```sh
wget -O /tmp/novodwarf-setup.sh https://novodwarf.github.io/NovoDwarf.OpenWRT.Packages/setup.sh
sh /tmp/novodwarf-setup.sh
```

## Пакеты

| Проект | Пакеты |
| --- | --- |
| [DNSBridge](https://github.com/NovoDwarf/DnsBridge) | `dnsbridge`, `luci-app-dnsbridge` |

Требования, совместимость и настройка описаны в репозитории проекта.

## Установка и обновление

Пример установки:
```sh
apk add luci-app-dnsbridge
```

Пример обновления:
```sh
apk update
apk add --upgrade dnsbridge luci-app-dnsbridge
```

## Лицензия

[MIT](LICENSE)
