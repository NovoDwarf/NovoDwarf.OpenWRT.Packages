#!/bin/sh
set -eu
mkdir -p /var/lock /var/run /tmp/opkg-lists
if command -v apk >/dev/null; then
    : >/etc/apk/repositories.d/distfeeds.list
    install="apk add"
    remove="apk del"
else
    : >/etc/opkg/distfeeds.conf
    install="opkg install"
    remove="opkg remove"
fi
wget -qO /tmp/setup.sh http://127.0.0.1:8080/0.1.0/setup.sh
sed -i 's|https://example.invalid|http://127.0.0.1:8080/0.1.0|' /tmp/setup.sh
sh /tmp/setup.sh
sh /tmp/setup.sh
$install feed-sample
$install luci-app-steer-dnsbridge
plugin=/usr/libexec/rpcd/steer.dnsbridge
view=/www/luci-static/resources/view/steer-dnsbridge.js
test -x "$plugin"
mkdir -p /var/run/ubus
ubusd &
sleep 1
rpcd &
sleep 1
ubus call steer.dnsbridge status | grep -q '"configured": false'
ubus call steer.dnsbridge check '{}' | grep -q '"error"'
test -s "$view"
"$plugin" list | grep -q '"save"'
"$plugin" call status | grep -q '"configured":false'
version=/usr/share/steer-dnsbridge/version
grep -q '^0\.1\.0-' "$version"
mkdir -p /etc/steer-dnsbridge
echo sample >/etc/steer-dnsbridge/token
test -x /usr/sbin/steer-dnsbridge
test -x /etc/init.d/steer-dnsbridge
test -x /usr/libexec/steer-dnsbridge
test ! -e /etc/rc.d/S99steer-dnsbridge
test "$(cat /usr/share/feed-test/feed-sample)" = 0.1.0
if command -v apk >/dev/null; then
    sed -i 's|8080/0.1.0|8080/0.2.0|' /etc/apk/repositories.d/community-openwrt.list
    apk update
    apk upgrade feed-sample steer-dnsbridge luci-app-steer-dnsbridge
else
    sed -i 's|8080/0.1.0|8080/0.2.0|' /etc/opkg/community-openwrt.conf
    opkg update
    opkg upgrade feed-sample steer-dnsbridge luci-app-steer-dnsbridge
fi
test "$(cat /usr/share/feed-test/feed-sample)" = 0.2.0
test -x /usr/sbin/steer-dnsbridge
grep -q '^0\.2\.0-' "$version"
test -x "$plugin"
test -s "$view"
test "$(cat /etc/steer-dnsbridge/token)" = sample
test ! -e /etc/rc.d/S99steer-dnsbridge
$install steer-dnsbridge
$remove luci-app-steer-dnsbridge
test ! -e "$plugin"
test ! -e "$view"
test -x /usr/sbin/steer-dnsbridge
$remove steer-dnsbridge
test ! -e /usr/sbin/steer-dnsbridge
test ! -e /etc/init.d/steer-dnsbridge
test -f /usr/share/feed-test/feed-sample
echo PASS
