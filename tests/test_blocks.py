import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import unittest
from nexus_core import parse, ast_to_blocks, blocks_to_code

class TestBlocks(unittest.TestCase):
    def test_roundtrip(self):
        code = 'starte "x"\nw 1\ndr enter 2 mal\nwh 3 {\n  w 0.5\n}\n'
        ast = parse(code)
        blocks = ast_to_blocks(ast)
        back = "\n".join(blocks_to_code(blocks))
        ast2 = parse(back)
        blocks2 = ast_to_blocks(ast2)
        self.assertEqual(blocks, blocks2)

    def test_roundtrip_if(self):
        code = 'wenn a ist 1 {\n  zeige "ja"\n} sonst {\n  zeige "nein"\n}\n'
        ast = parse(code)
        blocks = ast_to_blocks(ast)
        back = "\n".join(blocks_to_code(blocks))
        ast2 = parse(back)
        self.assertEqual(ast_to_blocks(ast2), blocks)

if __name__ == "__main__":
    unittest.main()
