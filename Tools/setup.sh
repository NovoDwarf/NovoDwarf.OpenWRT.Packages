#!/bin/sh
set -eu
base='@URL@'
[ "$(id -u)" = 0 ] || { echo "Run as root" >&2; exit 1; }
[ -f /etc/openwrt_release ] || { echo "OpenWrt required" >&2; exit 1; }
. /etc/openwrt_release
release=${DISTRIB_RELEASE:-}
case "$release" in
    25.12.*) patch=${release#25.12.} ;;
    *) echo "Unsupported OpenWrt release: $release (requires 25.12.x)" >&2; exit 1 ;;
esac
case "$patch" in ''|*[!0-9]*) echo "Unsupported OpenWrt release: $release" >&2; exit 1;; esac
command -v apk >/dev/null 2>&1 || { echo "OpenWrt 25.12 with apk required" >&2; exit 1; }
series=${release%.*}
arch=${DISTRIB_ARCH:-}
if [ -s /etc/apk/arch ]; then arch=$(cat /etc/apk/arch); fi
case "$arch" in ''|*[!a-z0-9_-]*) echo "Unknown architecture" >&2; exit 1;; esac
legacy=/etc/apk/repositories.d/community-openwrt.list
if [ -e "$legacy" ] || [ -L "$legacy" ]; then
    echo "Legacy feed configured: $legacy. Remove it manually before running this installer." >&2
    exit 1
fi
key=/etc/apk/keys/novodwarf.pem
conf=/etc/apk/repositories.d/novodwarf.list
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
url=$base/releases/packages-$series/$arch/novodwarf/packages.adb
wget -qO "$tmp/index" "$url" || { echo "No index at $url" >&2; exit 1; }
wget -qO "$tmp/key" "$base/keys/feed.pem"
echo "@pem@  $tmp/key" | sha256sum -c -
mkdir "$tmp/trust"
cp "$tmp/key" "$tmp/trust/feed.pem"
apk --keys-dir "$tmp/trust" verify "$tmp/index"
printf '%s\n' "$url" >"$tmp/repo"
if [ -L "$key" ] || { [ -e "$key" ] && ! cmp -s "$tmp/key" "$key"; }; then
    echo "Existing key differs, refusing replacement" >&2; exit 1
fi
if [ -L "$conf" ] || { [ -e "$conf" ] && ! cmp -s "$tmp/repo" "$conf"; }; then
    echo "Existing repository differs: $conf" >&2; exit 1
fi
mkdir -p "$(dirname "$key")" "$(dirname "$conf")"
newkey=0; newconf=0
if [ ! -e "$key" ]; then newkey=1; cp "$tmp/key" "$key"; fi
if [ ! -e "$conf" ]; then newconf=1; cp "$tmp/repo" "$conf"; fi
if ! apk update; then
    if [ "$newconf" = 1 ]; then rm -f "$conf"; fi
    if [ "$newkey" = 1 ]; then rm -f "$key"; fi
    exit 1
fi
echo "Repository ready: OpenWrt $series $arch"
