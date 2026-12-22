#!/bin/sh
set -eu
mkdir -p /var/lock /var/run
: >/etc/apk/repositories.d/distfeeds.list
wget -qO /tmp/setup.sh http://127.0.0.1:8080/0.1.0/setup.sh
sed -i 's|https://example.invalid|http://127.0.0.1:8080/0.1.0|' /tmp/setup.sh
conf=/etc/apk/repositories.d/novodwarf.list
key=/etc/apk/keys/novodwarf.pem
legacy=/etc/apk/repositories.d/community-openwrt.list
cp /etc/openwrt_release /tmp/openwrt_release
# Unsupported and legacy settings must leave trust and repositories untouched.
for release in 24.10.2 26.01.0 25.12.SNAPSHOT 25.12.; do
    sed "s/^DISTRIB_RELEASE=.*/DISTRIB_RELEASE='$release'/" /tmp/openwrt_release >/etc/openwrt_release
    if sh /tmp/setup.sh; then exit 1; fi
    test ! -e "$conf"
    test ! -e "$key"
done
cp /tmp/openwrt_release /etc/openwrt_release
printf 'legacy fixture\n' >"$legacy"
if sh /tmp/setup.sh; then exit 1; fi
test "$(cat "$legacy")" = 'legacy fixture'
test ! -e "$conf"
test ! -e "$key"
rm "$legacy"
if [ -f /etc/apk/arch ]; then cp /etc/apk/arch /tmp/arch; fi
for bad_arch in '../invalid' not_supported; do
    printf '%s\n' "$bad_arch" >/etc/apk/arch
    if sh /tmp/setup.sh; then exit 1; fi
    test ! -e "$conf"
    test ! -e "$key"
done
if [ -f /tmp/arch ]; then cp /tmp/arch /etc/apk/arch; else rm /etc/apk/arch; fi
sh /tmp/setup.sh
sh /tmp/setup.sh
grep -qx 'http://127.0.0.1:8080/0.1.0/releases/packages-25.12/x86_64/novodwarf/packages.adb' "$conf"
mkdir -p /etc/steer-dnsbridge
printf 'legacy fixture\n' >/etc/steer-dnsbridge/token
legacy_hash=$(sha256sum /etc/steer-dnsbridge/token)
apk add feed-sample luci-app-dnsbridge
plugin=/usr/libexec/rpcd/dnsbridge
view=/www/luci-static/resources/view/dnsbridge.js
test -x "$plugin"
test -s "$view"
mkdir -p /var/run/ubus
ubusd &
sleep 1
rpcd &
sleep 1
ubus call dnsbridge status | grep -q '"configured": false'
"$plugin" list | grep -q '"save"'
version=/usr/share/dnsbridge/version
grep -q '^0\.1\.0-' "$version"
mkdir -p /etc/dnsbridge
echo sample >/etc/dnsbridge/config.json
test -x /usr/sbin/dnsbridge
test -x /etc/init.d/dnsbridge
test -x /usr/libexec/dnsbridge
test ! -e /etc/rc.d/S99dnsbridge
sed -i 's|8080/0.1.0|8080/0.2.0|' "$conf"
apk update
apk upgrade feed-sample dnsbridge luci-app-dnsbridge
test "$(cat /usr/share/feed-test/feed-sample)" = 0.2.0
grep -q '^0\.2\.0-' "$version"
test "$(cat /etc/dnsbridge/config.json)" = sample
test ! -e /etc/rc.d/S99dnsbridge
apk add dnsbridge
apk del luci-app-dnsbridge
test ! -e "$plugin"
test ! -e "$view"
test -x /usr/sbin/dnsbridge
apk del dnsbridge
test ! -e /usr/sbin/dnsbridge
test ! -e /etc/init.d/dnsbridge
test "$(cat /etc/dnsbridge/config.json)" = sample
test "$legacy_hash" = "$(sha256sum /etc/steer-dnsbridge/token)"
echo PASS
