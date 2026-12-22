#!/bin/sh
set -eu
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
for version in 24.10.2 25.12.2; do
    file=openwrt-$version-x86-64-rootfs.tar.gz
    case "$version" in
        24.10.2) hash=5f3725bbeeb4fdfc1a0453de3b15b3f25ed15b5a56878429ea860fad1bf7e6b2 ;;
        25.12.2) hash=ddde721eb454c43b2a7494649e7342d718c4cb56bbbb59b42b0c728f1200decb ;;
    esac
    curl -fsSL --retry 3 "https://downloads.openwrt.org/releases/$version/targets/x86/64/$file" -o "$file"
    echo "$hash  $file" | sha256sum -c -
    docker import "$file" "feed-check:$version"
done
