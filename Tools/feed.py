"""Build a complete signed OpenWrt feed from local or released project bundles."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import urllib.request
import zipfile

from .contracts import validate_inputs
from .output import verify_tree, install_tree

ROOT = Path(__file__).resolve().parents[1]
IMAGE = 'novodwarf-openwrt-apk:local'

def api_request(owner, project, path, accept='application/vnd.github+json'):
    url = f'https://api.github.com/repos/{owner}/{project}/{path}'
    request = urllib.request.Request(url, headers={'Accept': accept})
    if token := os.getenv('GH_TOKEN'):
        # Release downloads may redirect to a signed storage URL.
        request.add_unredirected_header('Authorization', 'Bearer ' + token)
    return request


def latest(owner, project):
    request = api_request(owner, project, 'releases/latest')
   
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def fetch(owner, project, dest, expected_tag=None, asset_name='openwrt-bundle.zip', release=None):
    if release is None:
        release = latest(owner, project)
   
    if expected_tag and release['tag_name'] != expected_tag:
        raise ValueError(f"{project}: requested {expected_tag}, latest is {release['tag_name']}")
   
    asset = next((a for a in release['assets'] if a['name'] == asset_name), None)
    
    if not asset:
        raise ValueError(f"{project}: release {release['tag_name']} has no {asset_name}")
    
    asset_id = asset['id']
    if type(asset_id) is not int or asset_id <= 0:
        raise ValueError(f'{project}: invalid release asset ID')
    request = api_request(owner, project, f'releases/assets/{asset_id}', 'application/octet-stream')
    with urllib.request.urlopen(request, timeout=120) as src, dest.open('wb') as out:
        shutil.copyfileobj(src, out)
   
    if asset.get('digest') != 'sha256:' + hashlib.sha256(dest.read_bytes()).hexdigest():
        raise ValueError(f'Asset digest mismatch for {project}')
    
    with zipfile.ZipFile(dest) as bundle:
        manifest = json.loads(bundle.read('package.json'))
    
    if 'v' + manifest['version'] != release['tag_name']:
        raise ValueError(f"{project}: package version does not match {release['tag_name']}")
    
    print(project, release['tag_name'])

def docker(*args):
    subprocess.run(['docker', *args], check=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=['tools','keys','build'])
    parser.add_argument('--url')
    parser.add_argument('--owner', help='Read published GitHub releases instead of sibling projects')
    parser.add_argument('--project', help='Repository that requested the deployment')
    parser.add_argument('--tag', help='Expected latest stable release of that repository')
    parser.add_argument('--keys', default='openwrt-feed-dev-keys')
    parser.add_argument('--catalog', type=Path, default=ROOT/'catalog.json')
    parser.add_argument('--output', type=Path, default=ROOT/'out/site')
   
    args = parser.parse_args()
    
    if args.command == 'tools':
        docker('build', '-t', IMAGE, str(ROOT/'Tools'))
        return
   
    run = ['run','--rm','--network','none','-v',f'{ROOT}/Tools:/pkg:ro']
    
    if args.command == 'keys':
        docker(*run, '-v',args.keys+':/keys',IMAGE,'sh','keys.sh')
        return
    
    if not re.fullmatch(r'https://[A-Za-z0-9.-]+(:[0-9]+)?(/[A-Za-z0-9._-]+)*/?', args.url or ''):
        parser.error('Provide the public HTTPS --url')
    if any(segment in ('.', '..') for segment in args.url.split('/')):
        parser.error('Feed URL must not contain relative path segments')
    
    catalog = json.loads(args.catalog.read_text())
    
    if not catalog:
        parser.error('Empty catalog')
   
    packages = {}
    required = {}
    
    for name, entry in catalog.items():
        project, asset = (entry, 'openwrt-bundle.zip') if isinstance(entry, str) else (entry['project'], entry['asset'])
       
        if not re.fullmatch(r'[a-z0-9][a-z0-9._-]*\.zip', asset):
            parser.error('Invalid asset name')
        
        packages[name] = (project, asset)
        
        if isinstance(entry, dict):
            required[name] = entry.get("sameRelease", [])
    
    if bool(args.project) != bool(args.tag):
        parser.error('Provide both --project and --tag, or neither')
   
    if args.project and (not args.owner or args.project not in {p for p, _ in packages.values()}):
        parser.error('Unknown release project')
   
    if args.tag and not re.fullmatch(r'v[0-9]+[.][0-9]+[.][0-9]+', args.tag):
        parser.error('Expected a stable tag vX.Y.Z')
  
    site = args.output.resolve()
    
    if args.output.is_symlink() or site in (ROOT, ROOT.parent) or site in ROOT.parents:
        parser.error('Unsafe output directory')
    
    for protected in (ROOT/'Tools', ROOT/'Tests', ROOT/'.github', ROOT/'.git', args.catalog.resolve()):
        if site == protected or site in protected.parents or protected in site.parents:
            parser.error('Output overlaps sources')
   
    if not args.owner:
        for project, _ in packages.values():
            for folder in (project, project.replace('.', '-')):
                source = (args.catalog.resolve().parent.parent / folder).resolve()
                if site == source or site in source.parents or source in site.parents:
                    parser.error('Output overlaps input project')
   
    site.parent.mkdir(parents=True, exist_ok=True)
   
    if site.exists():
        verify_tree(site)
   
    with tempfile.TemporaryDirectory(dir=site.parent) as temp:
        inputs, feed = Path(temp,'inputs'), Path(temp,'feed')
        inputs.mkdir()
        feed.mkdir()
        (inputs/'url').write_text(args.url.rstrip('/'))
        releases = {}
        
        for name, (project, asset) in packages.items():
            
            if not re.fullmatch('[a-z0-9][a-z0-9+.-]*', name) or not re.fullmatch('[A-Za-z0-9][A-Za-z0-9._-]*',project):
                parser.error('Invalid catalog entry')
            
            dest = inputs/(name+'.zip')
            
            if args.owner:
                if project not in releases:
                    releases[project] = latest(args.owner, project)
                fetch(args.owner, project, dest, args.tag if project == args.project else None,
                      asset, releases[project])
            else:
                base = args.catalog.resolve().parent.parent
                source = base / project
                if not source.exists():
                    source = base / project.replace('.', '-')
                shutil.copyfile(source / 'out' / asset, dest)
       
        validate_inputs(inputs, packages, required)
        
        docker(*run, '-v',args.keys+':/keys:ro','-v',f'{inputs}:/inputs:ro','-v',f'{feed}:/feed', IMAGE,'python3','assemble.py')
        install_tree(feed, site)
    print(site)

if __name__ == '__main__':
    main()

