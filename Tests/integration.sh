#!/bin/sh
set -eu
python3 feed.py tools
python3 feed.py keys
sh Tests/rootfs.sh
python3 Tests/fixtures.py 0.1.0
python3 Tests/fixtures.py 0.2.0
python3 Tests/clients.py
