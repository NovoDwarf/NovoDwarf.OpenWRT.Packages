#!/bin/sh
set -eu
name=$1
version=$2
revision=$3
arch=$4
description=$5
deps=$6
ipkdeps=$7
root=$PWD/payload
mkdir -p control "/feed/apk/$arch" "/feed/opkg/$arch"
apkdir=/feed/apk/$arch
ipkdir=/feed/opkg/$arch
release=$version-r$revision
set -- -I "name:$name" -I "version:$release" -I "description:$description" -I "arch:$arch"
if [ -n "$deps" ]; then set -- "$@" -I "depends:$deps"; fi
for pair in preinst:pre-install postinst:post-install prerm:pre-deinstall postrm:post-deinstall preupgrade:pre-upgrade postupgrade:post-upgrade; do
    hook=${pair%:*}
    if [ -f "control/$hook" ]; then
        set -- "$@" --script "${pair#*:}:control/$hook"
    fi
done
apk mkpkg --sign-key /keys/apk.key "$@" -F "$root" -o "$apkdir/$name-$release.apk"
filename=${name}_${version}-${revision}_${arch}.ipk
cat >control/control <<EOF
Package: $name
Version: $version-$revision
Architecture: $arch
Section: net
Maintainer: OpenWrt Packages
Installed-Size: $(du -sb "$root" | cut -f1)
Description: $description
EOF
if [ -n "$ipkdeps" ]; then echo "Depends: $ipkdeps" >>control/control; fi
rm -f control/preupgrade control/postupgrade
echo 2.0 >debian-binary
tar -C control -czf control.tar.gz .
tar -C payload -czf data.tar.gz .
tar -czf "$ipkdir/$filename" ./debian-binary ./control.tar.gz ./data.tar.gz
cat control/control >>"$ipkdir/Packages"
printf 'Filename: %s\nSize: %s\nSHA256sum: %s\n\n' "$filename" "$(stat -c %s "$ipkdir/$filename")" "$(sha256sum "$ipkdir/$filename" | cut -d' ' -f1)" >>"$ipkdir/Packages"

