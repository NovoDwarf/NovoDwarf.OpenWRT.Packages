# Публикация

Владелец NovoDwarf публикует из приватного `NovoDwarf/DnsBridge` тег `vX.Y.Z`. Source CI собирает и проверяет архивы, запускает `pages.yml` в публичном feed; Pages публикует только APK, индексы, публичный ключ и setup.sh.

## GitHub Secrets

| Репозиторий | Secret | Права / содержимое |
| --- | --- | --- |
| DnsBridge | OPENWRT_PACKAGES_TOKEN | feed: Contents read, Actions read/write |
| Feed | STEER_DNSBRIDGE_TOKEN | DnsBridge: Contents read |
| Feed | FEED_KEYS_TGZ_BASE64 | архив apk.key, feed.pem |

Ключи создаются единожды и хранятся вне Git, с резервной копией. Для первой настройки (PowerShell 7):

```powershell
python feed.py tools
python feed.py keys --keys openwrt-feed-release-keys
$keys = docker run --rm --network none -v openwrt-feed-release-keys:/keys:ro novodwarf-openwrt-apk:local sh -c 'cd /keys && tar czf - apk.key feed.pem | base64 -w 0'
if (!$keys) { throw 'Empty signing archive' }
$keys | gh secret set FEED_KEYS_TGZ_BASE64 --repo NovoDwarf/NovoDwarf.OpenWRT.Packages
Remove-Variable keys
```

Variables: `PUBLISH_PAGES=true`, `FEED_URL=https://novodwarf.github.io/NovoDwarf.OpenWRT.Packages`. Settings → Pages → GitHub Actions. Без публикации результат — artifact openwrt-feed.

DNS App ZIP остаётся в приватном релизе. После выпуска проверьте CI, SHA256SUMS и подписи публичных APK.
