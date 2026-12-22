# Проверка feed

Соберите два архива DnsBridge, как описано в [Build.md](../Docs/Build.md). Нужен Docker x86-64 с Linux-контейнерами.

```sh
python -m unittest discover -s Tests
sh Tests/integration.sh
```

Integration использует официальный rootfs [25.12.2](https://downloads.openwrt.org/releases/25.12.2/targets/x86/64/), отдельный временный ключ и две тестовые версии архивов. Зависимости `steer-core`, `nftables`, `luci-base`, `rpcd` представлены тестовыми пакетами. Сервер работает в network namespace без внешней сети.

Проверяются подписи, установка, обновление, удаление, сохранение конфигурации, повтор setup и отказ на неподдерживаемой версии/старом источнике без изменения конфигурации. Это не тест полноценной загрузки OpenWrt с procd/fw4.
