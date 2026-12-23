#!/bin/sh
set -eu
keys="novodwarf-feed-test-$$"
trap 'docker volume rm "$keys" >/dev/null' EXIT
python3 -m Tools.feed tools
python3 -m Tools.feed keys --keys "$keys"
sh Tests/rootfs.sh
python3 Tests/fixtures.py 0.1.0 "$keys"
python3 Tests/fixtures.py 0.2.0 "$keys"
python3 Tests/clients.py
