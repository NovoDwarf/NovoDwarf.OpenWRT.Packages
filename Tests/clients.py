"""Run against imported OpenWrt rootfs images without external networking."""
from pathlib import Path
import subprocess
import time

root = Path(__file__).resolve().parents[1]

server = subprocess.check_output(['docker','run','--rm','-d','--network','none',
    '-v',f'{root}/out/test:/site:ro','novodwarf-openwrt-apk:local','python3','-m','http.server',
    '8080','--bind','127.0.0.1','--directory','/site'],text=True).strip()

try:
    time.sleep(2)
    result = []
   
    for version in ('25.12.2',):
        print(version,flush=True)
        client = subprocess.run(['docker','run','--rm','--network','container:'+server,
            '-v',f'{root}/Tests:/tests:ro','feed-check:'+version,'/bin/sh','/tests/client.sh'])
        result.append(client.returncode)
    
    if any(result):
        raise SystemExit(1)
finally:
    subprocess.run(['docker','stop','-t','1',server],check=True)

