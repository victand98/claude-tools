import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPOSITORY_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPOSITORY_ROOT / "scripts"))

import marketplace


class MarketplaceTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name) / "repository"
        shutil.copytree(REPOSITORY_ROOT, self.root, ignore=shutil.ignore_patterns(".git", ".codegraph", "__pycache__"))

    def test_new_plugin_passes_every_check(self):
        marketplace.create_plugin(self.root, "sample-plugin", "A sample plugin")

        marketplace.check(self.root)

    def test_rejects_invalid_name(self):
        with self.assertRaises(SystemExit):
            marketplace.create_plugin(self.root, "Bad Name", "A sample plugin")

    def test_detects_unregistered_plugin(self):
        (self.root / "plugins" / "orphan" / ".claude-plugin").mkdir(parents=True)
        marketplace.write_json(self.root / "plugins" / "orphan" / marketplace.PLUGIN_MANIFEST_FILE, {"name": "orphan"})

        self.assertTrue(marketplace.find_inconsistencies(self.root))


if __name__ == "__main__":
    unittest.main()
