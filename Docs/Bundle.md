# Формат архива пакета

Один ZIP содержит один пакет. По умолчанию используется `out/openwrt-bundle.zip`, для дополнительного архива укажите `project` и `asset` в каталоге. При загрузке релиза проверяются SHA-256 и версия тега.

```json
{
  "name": "my-tool",
  "version": "1.0.0",
  "revision": 1,
  "description": "Small OpenWrt utility",
  "targets": {"mipsel_24kc": "mipsle", "x86_64": "amd64"},
  "depends": [],
  "files": {"usr/bin/my-tool": "bin/{cpu}", "usr/share/my-tool/info": "info.txt"},
  "data": ["usr/share/my-tool/info"],
  "scripts": {"prerm": "scripts/prerm"}
}
```

`files` задаёт пути внутри пакета и исходные файлы ZIP; `{cpu}` подставляется из `targets`. Права 0755, для путей из `data` — 0644. Размер отдельного файла не более 64 МиБ. Секреты и настройки пользователя в архив не включаются.

Версия пакета `1.0.0-r1`. Hooks: `preinst`, `postinst`, `prerm`, `postrm`, `preupgrade`, `postupgrade`; тексты LF. `depends` задаёт зависимости, `sameRelease` связывает пакеты одного проекта: версия, ревизия и архитектуры должны совпадать, зависимость получает ограничение `>=1.0.0-r1`.
