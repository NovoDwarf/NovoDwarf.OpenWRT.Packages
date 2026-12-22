#!/bin/sh
set -eu
cd /feed
mkdir keys /tmp/trust
cp /keys/feed.pub /keys/feed.pem keys/
cp keys/feed.pem /tmp/trust/
usign -F -p keys/feed.pub >keys/opkg-id
chmod 644 keys/*
for dir in apk/*; do
    apk --keys-dir /tmp/trust mkndx --sign-key /keys/apk.key -o "$dir/packages.adb" "$dir"/*.apk
    apk --keys-dir /tmp/trust verify "$dir"/*.apk "$dir/packages.adb"
done
for dir in opkg/*; do
    gzip -n -c "$dir/Packages" >"$dir/Packages.gz"
    usign -S -m "$dir/Packages" -s /keys/opkg.key -x "$dir/Packages.sig"
    usign -V -m "$dir/Packages" -p keys/feed.pub -x "$dir/Packages.sig"
done
find apk opkg keys setup.sh -type f | sort | xargs sha256sum > SHA256SUMS
sha256sum -c SHA256SUMS >/dev/null

