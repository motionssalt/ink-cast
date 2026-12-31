import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from overlay import install_hand_palette


class HandPaletteTests(unittest.TestCase):
    def test_inset_adds_tint_without_replacing_ink_and_fails_on_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            recipes = root / 'recipes'
            recipes.mkdir()
            (recipes / 'demo.json').write_text(json.dumps({'skin': '#9a6440'}))
            js = root / 'fixture.js'
            draw = 'function demo(ctx,point,P){ctx.arc(point[0],point[1],11.5,0,7);ctx.fill()}'
            js.write_text(draw)
            install_hand_palette(js, recipes)
            result = js.read_text()
            self.assertIn('"demo": "#9a6440"', result)
            self.assertIn('11.5,0,7);ctx.fill()', result)
            self.assertIn('8.25,0,2*Math.PI', result)
            self.assertIn('Object.hasOwn(INKCAST_HAND_COLORS,P.c)', result)
            js.write_text(draw + '\n' + draw)
            with self.assertRaisesRegex(ValueError, 'uniquely'):
                install_hand_palette(js, recipes)
            self.assertEqual(js.read_text(), draw + '\n' + draw)
