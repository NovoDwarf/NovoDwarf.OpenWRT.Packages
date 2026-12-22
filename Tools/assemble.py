"""Offline signing stage. Never run package-supplied programs here."""
import hashlib
import os
import json
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

def checked(value, pattern):
    if not isinstance(value, str) or not re.fullmatch(pattern, value):
        raise ValueError(f'Invalid manifest value: {value!r}')
    return value

def write_file(bundle, source, target, mode):
    info = bundle.getinfo(source)
    if info.file_size > 64 * 1024**2:
        raise ValueError('File exceeds size limit')
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(bundle.read(info))
    target.chmod(mode)

def package(bundle, name):
    m = json.loads(bundle.read('package.json'))
    
    if checked(m['name'], r'[a-z0-9][a-z0-9+.-]*') != name:
        raise ValueError('Catalog name mismatch')
    
    version = checked(m['version'], r'[0-9]+\.[0-9]+\.[0-9]+')
    revision = checked(str(m['revision']), '[1-9][0-9]*')
    description = checked(m['description'], r'[^\r\n\x00]{1,250}')
    deps = [checked(x, '[a-z0-9][a-z0-9+.-]*') for x in m.get('depends', [])]
    
    linked = set(m.get('sameRelease', []))
    
    apk_deps = ' '.join(f'{x}>={version}-r{revision}' if x in linked else x for x in deps)
    ipk_deps = ', '.join(f'{x} (>= {version}-{revision})' if x in linked else x for x in deps)
    
    if not m['files'] or not m['targets']:
        raise ValueError('Empty payload or architecture list')
    
    for arch, cpu in sorted(m['targets'].items()):
       
        checked(arch, '[a-z0-9][a-z0-9_-]*')
        checked(cpu, '[a-zA-Z0-9_-]+')
       
        print(f'{name} {version}-{revision} {arch}', flush=True)
       
        with TemporaryDirectory() as work:
            for dest, source in m['files'].items():
                checked(dest, r'[a-zA-Z0-9_+.-]+(/[a-zA-Z0-9_+.-]+)*')
                
                if '..' in dest.split('/'):
                    raise ValueError('Path escapes package')
                mode = 0o644 if dest in m.get('data', []) else 0o755
                write_file(bundle, source.replace('{cpu}', cpu), Path(work,'payload',dest), mode)
           
            for hook, source in m.get('scripts', {}).items():
                checked(hook, 'preinst|postinst|prerm|postrm|preupgrade|postupgrade')
                write_file(bundle, source, Path(work,'control',hook), 0o755)
           
            subprocess.run(['sh','/pkg/pack.sh',name,version,revision,arch,description,apk_deps,ipk_deps], cwd=work, check=True)

for path in sorted(Path('/inputs').glob('*.zip')):
    with ZipFile(path) as bundle:
        package(bundle, path.stem)

setup = Path('/pkg/setup.sh').read_text().replace('@URL@', Path('/inputs/url').read_text())

for ext in ('pub','pem'):
    digest = hashlib.sha256(Path('/keys/feed.' + ext).read_bytes()).hexdigest()
    setup = setup.replace('@' + ext + '@', digest)

Path('/feed/setup.sh').write_text(setup)
subprocess.run(['sh','/pkg/index.sh'], check=True)

# The bind mount belongs to the caller. Let an unprivileged Linux user
# replace the previous feed on the next local build.
output = Path('/feed')
owner = output.stat()

if os.geteuid() == 0 and owner.st_uid != 0:
    for path in output.rglob('*'):
        os.chown(path, owner.st_uid, owner.st_gid, follow_symlinks=False)

