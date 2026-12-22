# Публикация через GitHub Pages

1. Создать публичные репозитории, включить закрытые сообщения об уязвимостях и выложить исходники. В NovoDwarf.OpenWrt.Packages выбрать GitHub Actions в Settings → Pages. Задать переменную FEED_URL с полным HTTPS-адресом сайта без setup.sh. Для пользовательского домена используется тот же параметр.
2. Подготовить отдельные постоянные ключи выпуска. На доверенной машине с собранным образом выполнить команды ниже в bash. Хранить резервную копию закрытых ключей вне Git. Файл base64 содержит секреты в открытом виде, его содержимое поместить в Actions secret FEED_KEYS_TGZ_BASE64. Не использовать ключи тестовой сборки.

```sh
umask 077
python3 feed.py keys --keys openwrt-feed-release-keys
docker run --rm --network none -v openwrt-feed-release-keys:/keys:ro openwrt-feed:local sh -c 'cd /keys && tar czf - apk.key feed.pem opkg.key feed.pub | base64 -w 0' > ../feed-keys.private
```

3. В Steer.DnsBridge настройте OPENWRT_PACKAGES_TOKEN с разрешением Actions: Read and write только для NovoDwarf.OpenWrt.Packages. После push тега vX.Y.Z мост создаёт релиз и запускает pages.yml в ветке main. При ручном запуске оставьте оба поля пустыми для полного обновления или передайте project и tag для проверки запрошенного релиза. Принимается последний стабильный релиз из каталога, с проверкой его версии и SHA-256.
4. [Переиспользуемый workflow](../.github/workflows/assemble.yml) получает последние стабильные релизы по GitHub API, проверяет SHA-256 из метаданных каждого архива и создаёт артефакт Pages. [Отдельное задание](../.github/workflows/pages.yml) публикует его. Внешним проектам не нужны ключи подписи или права изменения исходников.

[Проверки](../.github/workflows/check.yml) запускаются при push, pull request и вручную. Нужен доступный репозиторий Steer.DnsBridge того же владельца. При первоначальном размещении обоих проектов повторите проверку после загрузки второго. На чистом runner создаются временные ключи для тестовых пакетов. Workflow не получает секреты подписи выпуска и не публикует Pages.

Добавляйте только доверенные проекты. Подпись пакета подтверждает, что его содержимое принято владельцем репозитория. При установке скрипты пакетов работают от root. В CI сборщик не исполняет эти скрипты.

[GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages) · [GitHub Release assets](https://docs.github.com/en/rest/releases/assets) · [OpenWrt usign](https://github.com/openwrt/usign)
