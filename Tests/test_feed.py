import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from Tools.contracts import validate_inputs
from Tools.output import install_tree


class FeedTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.site = self.root / 'site'

    def tree(self, text):
        feed = self.root / 'staging'
        feed.mkdir()
        (feed / 'setup.sh').write_bytes(text)
        checksum = hashlib.sha256(text).hexdigest()
        (feed / 'SHA256SUMS').write_text(checksum + '  setup.sh\n')
       
        return feed

    def test_foreign_output(self):
        self.tree(b'foreign').rename(self.site)
       
        with self.assertRaises(ValueError):
            install_tree(self.tree(b'new'), self.site)
       
        self.assertEqual((self.site / 'setup.sh').read_bytes(), b'foreign')

    def test_extra_and_changed_files(self):
        install_tree(self.tree(b'first'), self.site)
        feed = self.tree(b'second')
        extra = self.site / 'notes'
        extra.write_text('keep')
       
        with self.assertRaises(ValueError):
            install_tree(feed, self.site)
        
        self.assertEqual(extra.read_text(), 'keep')
        extra.unlink()
        
        (self.site / 'setup.sh').write_bytes(b'changed')
       
        with self.assertRaises(ValueError):
            install_tree(feed, self.site)

    def test_signing_private_key_never_in_output(self):
        feed = self.tree(b'installer')
        keys = feed / 'keys'
        keys.mkdir()
        key = keys / 'apk.key'
        key.write_bytes(b'private fixture')
        with (feed / 'SHA256SUMS').open('a') as index:
            index.write(hashlib.sha256(key.read_bytes()).hexdigest() + '  keys/apk.key\n')
        with self.assertRaisesRegex(ValueError, 'Invalid feed path'):
            install_tree(feed, self.site)
        self.assertFalse(self.site.exists())

    def test_release_namespace(self):
        feed = self.tree(b'installer')
        name = 'releases/packages-25.12/x86_64/novodwarf/packages.adb'
        index = feed / name
        index.parent.mkdir(parents=True)
        index.write_bytes(b'index fixture')
        with (feed / 'SHA256SUMS').open('a') as sums:
            sums.write(hashlib.sha256(index.read_bytes()).hexdigest() + '  ' + name + '\n')
        install_tree(feed, self.site)
        self.assertEqual((self.site / name).read_bytes(), b'index fixture')

    def test_legacy_and_foreign_paths_rejected(self):
        for name in ('apk/x86_64/packages.adb', 'opkg/x86_64/Packages.gz',
                     'releases/packages-24.10/x86_64/novodwarf/packages.adb',
                     'releases/packages-25.12/x86_64/novodwarf/private.pem'):
            with TemporaryDirectory() as temp:
                feed = Path(temp).resolve()
                index = feed / name
                index.parent.mkdir(parents=True)
                index.write_bytes(b'data')
                (feed / 'SHA256SUMS').write_text(hashlib.sha256(b'data').hexdigest() + '  ' + name + '\n')
                with self.assertRaisesRegex(ValueError, 'Invalid feed path'):
                    install_tree(feed, self.site)

    def test_rollback_and_repeat(self):
        install_tree(self.tree(b'first'), self.site)
        feed = self.tree(b'second')
        rename = Path.rename

        def fail_install(src, dst):
            if src == feed:
                raise OSError('simulated installation failure')
            return rename(src, dst)

        with patch.object(Path, 'rename', fail_install), self.assertRaises(OSError):
            install_tree(feed, self.site)
       
        self.assertEqual((self.site / 'setup.sh').read_bytes(), b'first')
       
        install_tree(feed, self.site)
       
        self.assertEqual((self.site / 'setup.sh').read_bytes(), b'second')

    def test_linked_inputs(self):
        packages = {'app': ('project', 'app.zip'), 'ui': ('project', 'ui.zip')}
        base = dict(version='1.0.0', revision=1, files={'bin/app': 'file'}, targets={'x86_64': 'amd64'})
       
        for change in [{}, {'revision': 2}, {'targets': {'arm': 'arm'}}, {'sameRelease': []},
                       {'version': '2.0.0'}, {'files': {'bin/app': 'absent'}}]:
            for name in packages:
                data = dict(base, name=name)
                
                if name == 'ui':
                    data.update(depends=['app'], sameRelease=['app'])
                    data.update(change)
                with ZipFile(self.root / (name + '.zip'), 'w') as archive:
                    archive.writestr('package.json', json.dumps(data))
                    archive.writestr('file', b'data')
            with self.subTest(change=change):
                if change:
                    with self.assertRaises(ValueError):
                        validate_inputs(self.root, packages, {'ui': ['app']})
                else:
                    validate_inputs(self.root, packages, {'ui': ['app']})

