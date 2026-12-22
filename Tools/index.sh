#!/bin/sh
set -eu
cd /feed
mkdir keys /tmp/trust
cp /keys/feed.pem keys/
cp keys/feed.pem /tmp/trust/
chmod 644 keys/feed.pem
for dir in releases/packages-25.12/*/novodwarf; do
    apk --keys-dir /tmp/trust mkndx --sign-key /keys/apk.key -o "$dir/packages.adb" "$dir"/*.apk
    apk --keys-dir /tmp/trust verify "$dir"/*.apk "$dir/packages.adb"
done
find releases keys setup.sh -type f | sort | xargs sha256sum > SHA256SUMS
sha256sum -c SHA256SUMS >/dev/null
