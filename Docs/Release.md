# Выпуск пакетов из приватных репозиториев

## Доступ между репозиториями

Создайте два fine-grained personal access token у владельца NovoDwarf. Для каждого выберите Only select repositories и только целевой репозиторий. Храните токены в Settings → Secrets and variables → Actions → Repository secrets исходного репозитория.

| Где добавить секрет | Имя | Доступ токена |
|---|---|---|
| Steer.DnsBridge | OPENWRT_PACKAGES_TOKEN | NovoDwarf.OpenWRT.Packages, Contents read и Actions read and write |
| NovoDwarf.OpenWRT.Packages | STEER_DNSBRIDGE_TOKEN | Steer.DnsBridge, Contents read |

Проверкам нужны оба токена. Первый также запускает pages.yml, второй читает приватные релизы и скачивает архивы через API. Встроенный GITHUB_TOKEN используется для релиза в текущем проекте. Сборка, подпись, публикация и повторные запуски ограничены аккаунтом NovoDwarf и оригинальными репозиториями; публичный CI не клонирует приватный исходный код. Не выдавайте доступ к закрытому исходному коду недоверенным изменениям.

## Подпись пакетов

Для выпуска добавьте в NovoDwarf.OpenWRT.Packages секрет `FEED_KEYS_TGZ_BASE64`. Создайте постоянные ключи один раз на доверенной машине в корне этого репозитория. Пример для PowerShell 7 с Docker Desktop и GitHub CLI, авторизованным для управления секретами.

```powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
python feed.py tools
python feed.py keys --keys openwrt-feed-release-keys
$keys = docker run --rm --network none -v openwrt-feed-release-keys:/keys:ro openwrt-feed:local sh -c 'cd /keys && tar czf - apk.key feed.pem opkg.key feed.pub | base64 -w 0'
if (!$keys) { throw 'Empty signing archive' }
$keys | gh secret set FEED_KEYS_TGZ_BASE64 --repo NovoDwarf/NovoDwarf.OpenWRT.Packages
Remove-Variable keys
```

Если том с ключами уже существует, пропустите генерацию. Сделайте защищённую резервную копию тома вне Git. Base64 не шифрует секреты. Не используйте тестовые ключи. Для push в ветку и PR постоянные ключи не нужны.

## Первый выпуск

1. Сохраните токены, отправьте main сначала в NovoDwarf.OpenWRT.Packages, затем в Steer.DnsBridge. Дождитесь успешных проверок обеих веток. Verify feed builder проверяет только сборщик; полная установка, обновление и удаление пакетов тестируются в приватном CI моста.
2. После успешных проверок и добавления ключей отправьте новый тег `vX.Y.Z` из Steer.DnsBridge. Первый workflow создаст приватный релиз и передаст имя проекта и тег в pages.yml на main.
3. При включённом Pages готовый фид доступен по FEED_URL. Если Pages выключен, скачайте артефакт `openwrt-feed` в Actions. Он содержит подписанные пакеты и индексы, публичные ключи, SHA256SUMS и setup.sh. В приватном релизе моста скачайте `Steer.DnsBridge.TechnitiumDns.zip` для Technitium. Отдельный тег в репозитории пакетов не нужен.

При сбое после создания релиза запустите pages.yml вручную с project=`Steer.DnsBridge` и tag последнего стабильного релиза. Без обоих параметров пересобирается весь каталог. Старые запросы и несовпадающие хеши отклоняются.

## Где разместить фид

По умолчанию Pages отключён. Без переменной `FEED_URL` архив предназначен для ручного получения пакетов. В setup.sh будет адрес example.invalid. Чтобы подключить фид на роутере, выберите один вариант.

- **Внутренний HTTPS-сервер.** Укажите его базовый URL в Actions → Variables → `FEED_URL`, например `https://packages.example.org/openwrt`. Оставьте `PUBLISH_PAGES` выключенным. Распакуйте содержимое артефакта на сервере по этому адресу.
- **GitHub Pages.** Проверьте, что тариф поддерживает Pages из приватного репозитория и публикация пакетов допустима. Сайт может быть общедоступным. Выберите Settings → Pages → GitHub Actions. Укажите `FEED_URL=https://novodwarf.github.io/NovoDwarf.OpenWRT.Packages` и `PUBLISH_PAGES=true` в Variables.

После изменения переменных пересоберите фид. В FEED_URL не включайте setup.sh, токены или пароль. Для установки используйте [команды из README](../README.md) с адресом своего сервера. Роутеру нужен доступ к файлам без авторизации в GitHub.
