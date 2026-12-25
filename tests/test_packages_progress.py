import sys, os, tempfile, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import unittest
import progress
import packages

class TestProgress(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mktemp(suffix=".json")
        progress.PROGRESS_FILE = self.tmp
    def tearDown(self):
        try: os.remove(self.tmp)
        except FileNotFoundError: pass
    def test_save_load(self):
        progress.save(progress.default_state())
        st = progress.load()
        self.assertEqual(st["xp"], 0)
        progress.complete("start_script")
        st2 = progress.load()
        self.assertIn("start_script", st2["done"])
        self.assertGreater(st2["xp"], 0)

class TestPackages(unittest.TestCase):
    def test_internal_package(self):
        pm = packages.PackageManager()
        self.assertTrue(pm.use("nexus2d"))
        self.assertIn("nexus2d", pm.list_loaded())

if __name__ == "__main__":
    unittest.main()
