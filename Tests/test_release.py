"""Check release selection and integrity without credentials or network access."""
from hashlib import sha256
import os
from urllib.request import HTTPRedirectHandler
from io import BytesIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from feed import fetch


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
       
        self.addCleanup(temp.cleanup)
        self.dest = Path(temp.name) / "bundle.zip"
       
        data = BytesIO()
        
        with ZipFile(data, "w") as archive:
            archive.writestr("package.json", json.dumps({"version": "1.2.3"}))
       
        self.bundle = data.getvalue()
        self.release = {
            "tag_name": "v1.2.3",
            "assets": [{
                "name": "openwrt-bundle.zip",
                "id": 123,
                "digest": "sha256:" + sha256(self.bundle).hexdigest(),
            }],
        }

    def download(self, tag):
        responses = [BytesIO(json.dumps(self.release).encode()), BytesIO(self.bundle)]
        with patch("feed.urllib.request.urlopen", side_effect=responses):
            fetch("NovoDwarf", "Steer.DnsBridge", self.dest, tag)

    def test_secondary_asset(self):
        name = "luci-app-steer-dnsbridge-bundle.zip"
        self.release["assets"][0]["name"] = name
        with patch("feed.urllib.request.urlopen", return_value=BytesIO(self.bundle)):
            fetch("NovoDwarf", "Steer.DnsBridge", self.dest, "v1.2.3", name, self.release)
        self.assertEqual(self.dest.read_bytes(), self.bundle)

    def test_private_asset_download(self):
        responses = [BytesIO(json.dumps(self.release).encode()), BytesIO(self.bundle)]
        with patch.dict(os.environ, GH_TOKEN="test-only"), patch(
            "feed.urllib.request.urlopen", side_effect=responses
        ) as send:
            fetch("NovoDwarf", "Steer.DnsBridge", self.dest, "v1.2.3")
        metadata, asset = (call.args[0] for call in send.call_args_list)
        for request in (metadata, asset):
            self.assertEqual(request.get_header("Authorization"), "Bearer test-only")
        self.assertEqual(asset.full_url, "https://api.github.com/repos/NovoDwarf/Steer.DnsBridge/releases/assets/123")
        self.assertEqual(asset.get_header("Accept"), "application/octet-stream")
        redirect = HTTPRedirectHandler().redirect_request(
            asset, None, 302, "Found", {}, "https://storage.example.invalid/bundle"
        )
        self.assertFalse(redirect.has_header("Authorization"))

    def test_exact_release(self):
        self.download("v1.2.3")
        self.assertEqual(self.dest.read_bytes(), self.bundle)

    def test_old_dispatch(self):
        with self.assertRaisesRegex(ValueError, "latest"):
            self.download("v1.2.2")
        self.assertFalse(self.dest.exists())

    def test_inconsistent_manifest(self):
        self.release["tag_name"] = "v1.2.4"
        with self.assertRaisesRegex(ValueError, "version"):
            self.download("v1.2.4")

    def test_corrupted_asset(self):
        self.bundle += b"broken"
        with self.assertRaisesRegex(ValueError, "digest"):
            self.download("v1.2.3")

    def test_missing_asset(self):
        self.release["assets"].clear()
        with self.assertRaisesRegex(ValueError, "no openwrt-bundle"):
            self.download("v1.2.3")

