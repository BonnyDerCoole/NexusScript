import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import unittest
from nexus_core import tokenize, parse, run_source, KEYWORDS_DE, KEYWORDS_EN

class TestCore(unittest.TestCase):
    def test_shortcuts(self):
        src = "st \"x\"\nw 1\ndr enter 2 mal\nz a = 5\nzg \"hi\"\nwh 2 { w 0 }\n"
        ast = parse(src)
        self.assertEqual(ast["kind"], "program")

    def test_lang_switch(self):
        de = "starte \"x\"\nwarte 1\n"
        en = "start \"x\"\nwait 1\n"
        a1 = parse(de, "de")
        a2 = parse(en, "en")
        self.assertEqual([s["kind"] for s in a1["body"]], [s["kind"] for s in a2["body"]])

    def test_run(self):
        out = []
        run_source('zeige "hi"', on_show=lambda v: out.append(v))
        self.assertEqual(out, ["hi"])

    def test_error_line(self):
        from nexus_core import NexusError
        try:
            parse('zeige 123abc', "de")
        except NexusError as e:
            self.assertIsNotNone(e)
        # unknown char
        try:
            parse('zeige @', "de")
            self.fail("expected error")
        except NexusError as e:
            self.assertIn("Zeile", str(e))

if __name__ == "__main__":
    unittest.main()
