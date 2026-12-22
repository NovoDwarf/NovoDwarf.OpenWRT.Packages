"""Disposable package catalog with fixture dependencies, never published."""
import json
from pathlib import Path
import subprocess
import sys
import zipfile

root = Path(__file__).resolve().parents[1]
test = root / 'out/test'
catalog = test / 'repo/catalog.json'
catalog.parent.mkdir(exist_ok=True, parents=True)
product_dir = root.parent / 'Steer.DnsBridge'

if not product_dir.exists():
    product_dir = root.parent / 'Steer-DnsBridge'

names = ['steer-dnsbridge', 'luci-app-steer-dnsbridge', 'luci-base', 'rpcd', 'steer-core', 'nftables', 'feed-sample']
entries = {name: name for name in names}
ui = 'luci-app-steer-dnsbridge'
entries[ui] = dict(project='steer-dnsbridge', asset=ui+'-bundle.zip')
catalog.write_text(json.dumps(entries))

for name in names:
    output = test / name / 'out/openwrt-bundle.zip'
    
    if name == ui:
        output = test / 'steer-dnsbridge/out' / entries[ui]['asset']
   
    output.parent.mkdir(exist_ok=True, parents=True)
   
    with zipfile.ZipFile(output, 'w') as bundle:
        if name in (ui, 'steer-dnsbridge'):
            with zipfile.ZipFile(product_dir/'out'/output.name) as product:
                
                m = json.loads(product.read('package.json'))
                original = f"{m['version']}-{m['revision']}".encode()
                m['version'] = sys.argv[1]
                updated = f"{m['version']}-{m['revision']}".encode()
                
                for entry in product.namelist():
                    if entry == 'package.json' or (entry.startswith('linux/') and entry != 'linux/amd64'):
                        continue
                    data = product.read(entry)
                    if entry in ('version', 'view.js'):
                        data = data.replace(original, updated)
                    bundle.writestr(entry, data)
        else:
            m = dict(name=name, version='0.0.1', revision=1, description='Disposable test package', files={'usr/share/feed-test/' + name: 'marker'}, data=['usr/share/feed-test/' + name])
           
            if name == 'feed-sample':
                m['version'] = sys.argv[1]
            
            bundle.writestr('marker', m['version'])
       
        m['targets'] = {'x86_64': 'amd64'}
        bundle.writestr('package.json', json.dumps(m))

subprocess.run([sys.executable,root/'feed.py','build', 
            '--catalog', catalog, 
            '--output',test/sys.argv[1], 
            '--url','https://example.invalid'],
            check=True)

