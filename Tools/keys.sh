#!/bin/sh
set -eu
umask 077
cd /keys
for f in apk.key feed.pem; do
    [ ! -e "$f" ] || { echo "Refusing to overwrite $f" >&2; exit 1; }
done
openssl genrsa -out apk.key 3072
openssl rsa -in apk.key -pubout -out feed.pem
