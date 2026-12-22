#!/bin/sh
set -eu
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
version=25.12.2
file=openwrt-$version-x86-64-rootfs.tar.gz
curl -fsSL --retry 3 "https://downloads.openwrt.org/releases/$version/targets/x86/64/$file" -o "$file"
echo "ddde721eb454c43b2a7494649e7342d718c4cb56bbbb59b42b0c728f1200decb  $file" | sha256sum -c -
docker import "$file" "feed-check:$version"
