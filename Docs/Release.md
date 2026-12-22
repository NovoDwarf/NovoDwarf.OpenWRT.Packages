# Публикация feed

Приватный исходный репозиторий: `NovoDwarf/DnsBridge` (после переименования). Публичный feed: `NovoDwarf/NovoDwarf.OpenWRT.Packages`. Сборка, подпись, публикация разрешены только владельцу `NovoDwarf`, на main. Исходный код не публикуется в feed.

## Секреты

| Репозиторий | Секрет | Права |
| --- | --- | --- |
| DnsBridge | `OPENWRT_PACKAGES_TOKEN` | feed: Contents read, Actions read/write |
| NovoDwarf.OpenWRT.Packages | `STEER_DNSBRIDGE_TOKEN` | DnsBridge: Contents read |
| NovoDwarf.OpenWRT.Packages | `FEED_KEYS_TGZ_BASE64` | архив `apk.key` и `feed.pem` |

Уже настроенные ключи не пересоздавайте. Старый секрет с дополнительными OPKG-ключами подходит: сборка извлекает только APK-файлы. Если потребуется создать новые ключи на доверенной машине (PowerShell 7):

```powershell
python feed.py tools
python feed.py keys --keys openwrt-feed-release-keys
$keys = docker run --rm --network none -v openwrt-feed-release-keys:/keys:ro novodwarf-openwrt-apk:local sh -c 'cd /keys && tar czf - apk.key feed.pem | base64 -w 0'
if (!$keys) { throw 'Empty signing archive' }
$keys | gh secret set FEED_KEYS_TGZ_BASE64 --repo NovoDwarf/NovoDwarf.OpenWRT.Packages
Remove-Variable keys
```

Храните резервную копию ключа вне Git. Base64 не шифрует секрет.

## Выпуск

1. Проверьте source и feed в main. В DnsBridge создайте тег `vX.Y.Z`: его workflow передаст имя проекта `DnsBridge` и тег в `pages.yml`.
2. Сборщик скачает точный последний релиз по SHA-256, подпишет APK и `packages.adb`. Включение Pages задаётся `PUBLISH_PAGES=true` и `FEED_URL=https://novodwarf.github.io/NovoDwarf.OpenWRT.Packages` (Settings → Pages → GitHub Actions).
3. Если Pages выключен, результат — артефакт `openwrt-feed`. Если включен — сайт заменяется новым поколением feed. Перед первой публикацией формата v2 отдельно решите судьбу прежних публичных файлов; локальная сборка их не изменяет.

Приложение `DnsBridge.TechnitiumDns.zip` остаётся отдельным артефактом приватного релиза. Повторный запуск `pages.yml` с `project=DnsBridge` и точным тегом пересобирает полный каталог; пустые параметры обновляют его вручную.
