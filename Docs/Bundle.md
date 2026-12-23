# Bundle

ZIP содержит манифест пакета и файлы:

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

Версия APK: `1.0.0-r1`. {cpu} берётся из targets; files задаёт путь установки и файл ZIP. Обычные файлы 0755, data 0644. Файл ≤64 МиБ. Hooks: preinst, postinst, prerm, postrm, preupgrade, postupgrade (LF). `sameRelease` связывает пакеты проекта по версии/ревизии/архитектуре. Не включайте ключи или пользовательскую конфигурацию.

Название архива и репозиторий задаются в catalog.json.
