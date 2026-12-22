"""Only replace an intact output tree created by this builder."""
import hashlib
from pathlib import Path
import re
import shutil
import tempfile

MARKER = '.novodwarf-feed-v2'


def digest(path):
    h = hashlib.sha256()
   
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
   
    return h.hexdigest()


def verify_tree(site, *, new=False):
    if site.is_symlink() or not site.is_dir():
        raise ValueError(f'Invalid output path: {site}')
    
    index = site / 'SHA256SUMS'
    marker = site / MARKER
   
    if not new and (not marker.is_file() or marker.read_text() != digest(index)):
        raise ValueError(f'Unrecognized or modified output: {site}. Choose a new --output.')
   
    expected = {index, marker}
   
    for line in index.read_text().splitlines():
        checksum, _, name = line.partition('  ')
        
        if not re.fullmatch(r'(?:setup\.sh|releases/packages-25\.12/[a-z0-9][a-z0-9_-]*/novodwarf/(?:[a-z0-9][a-z0-9+.-]*-[0-9]+\.[0-9]+\.[0-9]+-r[1-9][0-9]*\.apk|packages\.adb)|keys/feed\.pem)', name) or '..' in name.split('/'):
            raise ValueError(f'Invalid feed path: {name}')
       
        path = site / name
       
        if not path.is_file() or digest(path) != checksum:
            raise ValueError(f'Missing or modified file: {path}')
        expected.add(path)
        expected.update(path.parents)

    if site / 'setup.sh' not in expected:
        raise ValueError('Missing feed installer')
   
    for path in site.rglob('*'):
        if path.is_symlink() or path.resolve() != path or path not in expected:
            raise ValueError(f'Unexpected file or link: {path}')
   
    if new:
        marker.write_text(digest(index))


def install_tree(feed, site):
    verify_tree(feed, new=True)
    
    if not site.exists():
        feed.rename(site)
        return
   
    verify_tree(site)
    # Keep the backup outside the temporary build tree, even if rollback fails.
    backup = Path(tempfile.mkdtemp(prefix='.feed-backup-', dir=site.parent))
    old = backup / 'previous'
    site.rename(old)
   
    try:
        verify_tree(old)
        feed.rename(site)
    except Exception:
        if not site.exists():
            old.rename(site)
            backup.rmdir()
        raise
    shutil.rmtree(backup)

