"""Check the release pins and exercise validation without downloading any model."""
import hashlib
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("model_v4", ROOT / "scripts/model_v4.py")
assets = importlib.util.module_from_spec(spec)
spec.loader.exec_module(assets)


class AssetTests(unittest.TestCase):
    def test_worker_pins_match_installer(self):
        worker = (ROOT / "app/worker.py").read_text()
        self.assertIn(assets.HASHES["gigaam_v4/model.py"], worker)
        self.assertIn(assets.DIRECTORY, worker)
        self.assertIn(assets.DIRECTORY, (ROOT / "app/GigaFlow.swift").read_text())

    def test_reject_missing_changed_and_linked_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = b"test only"
            digest = hashlib.sha256(data).hexdigest()
            path = root / "gigaam_v4/model.py"
            path.parent.mkdir()
            with patch.object(assets, "HASHES", {"gigaam_v4/model.py": digest}):
                with self.assertRaises(RuntimeError):
                    assets.file_manifest(root)
                path.write_bytes(data)
                self.assertEqual(assets.file_manifest(root)["gigaam_v4/model.py"]["sha256"], digest)
                path.write_bytes(b"edited")
                with self.assertRaises(RuntimeError):
                    assets.file_manifest(root)
                path.unlink()
                sibling = root / "other.py"
                sibling.write_bytes(data)
                path.symlink_to(sibling)
                with self.assertRaises(RuntimeError):
                    assets.file_manifest(root)
