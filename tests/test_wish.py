import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import unittest
from wish_flow import parse_wish, apply_sliders, apply_sliders_to_blocks

class TestWish(unittest.TestCase):
    def test_exact_sentence(self):
        cmds, sliders, code, blocks = parse_wish("oeffne editor, warte 2 sekunden, druecke 3 mal enter")
        self.assertEqual(cmds[0][0], "start")
        self.assertEqual(cmds[1], ("wait", 2.0))
        self.assertEqual(cmds[2], ("press", "enter", 3))
        self.assertIn("w 2", code)
        self.assertEqual(sliders["wartezeit"], 2.0)
        self.assertEqual(sliders["anzahl"], 3)

    def test_sliders_change_code(self):
        cmds, sliders, code, blocks = parse_wish("oeffne editor, warte 2 sekunden, druecke 3 mal enter")
        sliders["wartezeit"] = 5
        sliders["anzahl"] = 7
        new = apply_sliders(code, sliders)
        self.assertIn("w 5", new)
        self.assertIn("dr enter 7 mal", new)

    def test_sliders_change_blocks(self):
        cmds, sliders, code, blocks = parse_wish("oeffne editor, warte 2 sekunden, druecke 3 mal enter")
        sliders["wartezeit"] = 5
        sliders["anzahl"] = 7
        apply_sliders_to_blocks(blocks, sliders)
        self.assertEqual(blocks[1]["seconds"], 5)
        self.assertEqual(blocks[2]["count"], 7)

    def test_unknown_visible(self):
        cmds, sliders, code, blocks = parse_wish("mach etwas unbekanntes")
        self.assertIn("# nicht verstanden", code)

    def test_extended_rules(self):
        for w in ["setze farbe auf rot", "zeige hallo", "wiederhole 5 mal druecke enter", "oeffne rechner"]:
            cmds, sliders, code, blocks = parse_wish(w)
            self.assertNotIn("# nicht verstanden", code)

if __name__ == "__main__":
    unittest.main()
