import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import unittest
from transpiler import transpile
from nexus_core import parse, NexusError

class TestTranspiler(unittest.TestCase):
    def test_vars_if_for_calls(self):
        src = "let x = 5\nif x == 5:\n    print('ja')\nfor i in range(3):\n    wait(1)\n    press('enter', 2)\n"
        code = transpile(src)
        self.assertIn("setze x = 5", code)
        self.assertIn("wenn", code)
        self.assertIn("wiederhole", code)
        self.assertIn("warte 1", code)
        self.assertIn("druecke", code)
        # parseable
        parse(code)

    def test_friendly_error(self):
        try:
            transpile("foo(1)\n")
            self.fail("expected error")
        except NexusError as e:
            self.assertIn("Zeile", str(e))
            self.assertTrue(e.hint)

if __name__ == "__main__":
    unittest.main()
