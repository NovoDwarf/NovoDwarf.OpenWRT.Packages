# Тесты feed

Нужны два bundle ZIP ([сборка](../Docs/Build.md)) и Linux Docker x86-64.

```sh
python -m unittest discover -s Tests
sh Tests/integration.sh
```

Integration использует изолированный OpenWrt 25.12.2 rootfs и временные ключи: подпись, установка, обновление, удаление, сохранение конфигурации и отказ неподдерживаемой версии. Зависимости здесь тестовые; procd/fw4 на реальном роутере проверяются отдельно.
