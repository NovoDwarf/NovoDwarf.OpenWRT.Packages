#!/bin/sh
set -eu
name=$1
version=$2
revision=$3
arch=$4
description=$5
deps=$6
root=$PWD/payload
apkdir=/feed/releases/packages-25.12/$arch/novodwarf
mkdir -p control "$apkdir"
release=$version-r$revision
set -- -I "name:$name" -I "version:$release" -I "description:$description" -I "arch:$arch"
if [ -n "$deps" ]; then set -- "$@" -I "depends:$deps"; fi
for pair in preinst:pre-install postinst:post-install prerm:pre-deinstall postrm:post-deinstall preupgrade:pre-upgrade postupgrade:post-upgrade; do
    hook=${pair%:*}
    if [ -f "control/$hook" ]; then set -- "$@" --script "${pair#*:}:control/$hook"; fi
done
apk mkpkg --sign-key /keys/apk.key "$@" -F "$root" -o "$apkdir/$name-$release.apk"
