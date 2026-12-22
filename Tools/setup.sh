#!/bin/sh
set -eu
base='@URL@'
[ "$(id -u)" = 0 ] || { echo "Run as root" >&2; exit 1; }
[ -f /etc/openwrt_release ] || { echo "OpenWrt required" >&2; exit 1; }
. /etc/openwrt_release
arch=${DISTRIB_ARCH:-}
if command -v apk >/dev/null 2>&1; then
    manager=apk
    if [ -s /etc/apk/arch ]; then arch=$(cat /etc/apk/arch); fi
    index=packages.adb
    ext=pem
    hash='@pem@'
    key=/etc/apk/keys/community-openwrt.pem
    conf=/etc/apk/repositories.d/community-openwrt.list
elif command -v opkg >/dev/null 2>&1; then
    manager=opkg
    index=Packages.gz
    ext=pub
    hash='@pub@'
    conf=/etc/opkg/community-openwrt.conf
else
    echo "Missing apk or opkg" >&2; exit 1
fi
case "$arch" in ''|*[!A-Za-z0-9_-]*) echo "Unknown architecture" >&2; exit 1;; esac
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
url=$base/$manager/$arch
wget -qO "$tmp/index" "$url/$index" || { echo "No index at $url/$index" >&2; exit 1; }
wget -qO "$tmp/key" "$base/keys/feed.$ext"
echo "$hash  $tmp/key" | sha256sum -c -
if [ "$manager" = opkg ]; then
    id=$(usign -F -p "$tmp/key")
    case "$id" in ''|*[!0-9a-fA-F]*) exit 1;; esac
    key=/etc/opkg/keys/$id
    wget -qO "$tmp/sig" "$url/Packages.sig"
    gzip -dc "$tmp/index" >"$tmp/Packages"
    usign -V -m "$tmp/Packages" -p "$tmp/key" -x "$tmp/sig"
    echo "src/gz community_openwrt $url" >"$tmp/repo"
else
    mkdir "$tmp/trust"
    cp "$tmp/key" "$tmp/trust/feed.pem"
    apk --keys-dir "$tmp/trust" verify "$tmp/index"
    echo "$url/$index" >"$tmp/repo"
fi
mkdir -p "$(dirname "$key")" "$(dirname "$conf")"
if [ -e "$key" ] && ! cmp -s "$tmp/key" "$key"; then
    echo "Existing key differs, refusing replacement" >&2; exit 1
fi
if [ -e "$conf" ] && ! cmp -s "$tmp/repo" "$conf"; then
    echo "Existing repository differs: $conf" >&2; exit 1
fi
newkey=0; newconf=0
if [ ! -e "$key" ]; then newkey=1; cp "$tmp/key" "$key"; fi
if [ ! -e "$conf" ]; then newconf=1; cp "$tmp/repo" "$conf"; fi
if ! "$manager" update; then
    if [ "$newconf" = 1 ]; then rm -f "$conf"; fi
    if [ "$newkey" = 1 ]; then rm -f "$key"; fi
    exit 1
fi
echo "Repository ready: $manager $arch"

