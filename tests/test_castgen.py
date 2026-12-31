import os, sys, unittest
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "castgen"))
import faces, tint


class Faces(unittest.TestCase):
    def test_size_transparency_and_all_distinct(self):
        seen = set()
        for n in faces.EXPRESSIONS:
            im = faces.face(n)
            self.assertEqual((im.size, im.mode), ((876, 574), "RGBA"))
            self.assertEqual(im.getpixel((0, 0))[3], 0)
            seen.add(im.tobytes())
        self.assertEqual(len(seen), len(faces.EXPRESSIONS))
        self.assertTrue(set(faces.STOCK_NAMES) <= set(faces.EXPRESSIONS))

    def test_deterministic_and_styled(self):
        self.assertTrue(faces.face("smile").tobytes() == faces.face("smile").tobytes())
        self.assertFalse(faces.face("smile").tobytes() == faces.face("smile", {"eye_gap": faces.DEFAULT["eye_gap"] + 40}).tobytes())


class FaceRange(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.made = {n: faces.face(n) for n in faces.EXPRESSIONS}

    def test_grid_story_and_engine_names_all_exist(self):
        self.assertEqual(len(set(faces.GRID)), 25)
        self.assertEqual(set(faces.GRID) | set(faces.STOCK_NAMES) | set(faces.STORY_NAMES),
                         set(faces.EXPRESSIONS))

    def test_nothing_is_clipped_or_empty(self):
        for n, im in self.made.items():
            l, t, r, b = im.getchannel("A").getbbox()
            self.assertTrue(l > 0 and t > 0 and r < faces.W and b < faces.H, (n, l, t, r, b))

    def test_eye_whites_survive_tint(self):
        head = Image.new("RGBA", (940, 940), (0, 0, 0, 0))
        ImageDraw.Draw(head).ellipse([10, 10, 930, 930], fill=(244, 240, 236, 255),
                                     outline=(24, 20, 22, 255), width=16)
        for n in ("smile", "shock", "crying", "furious_blush"):
            im = head.copy()
            im.alpha_composite(self.made[n], (32, 200))
            out = tint.tint(im, "#8d5524")
            for side in (-1, 1):
                xy = (32 + int(faces.CX + side * faces.DEFAULT["eye_gap"] / 2) - 45, 200 + int(faces.EY) + 12)
                self.assertGreater(min(out.getpixel(xy)[:3]), 225, (n, side))

    def test_dark_skin_gets_heavier_ink(self):
        self.assertGreater(faces.style_for({"skin": "#5c3317"})["line"], faces.DEFAULT["line"])
        self.assertNotIn("line", faces.style_for({"skin": "#c68642"}))


class Tint(unittest.TestCase):
    def test_only_skin_changes(self):
        im = Image.new("RGBA", (200, 260), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([20, 20, 180, 180], fill=(244, 240, 236, 255), outline=(20, 20, 20, 255), width=6)
        d.rectangle([60, 40, 140, 70], fill=(30, 25, 25, 255))     # hair
        d.rectangle([50, 190, 150, 250], fill=(30, 90, 200, 255))  # shirt
        d.rectangle([90, 200, 110, 215], fill=(245, 245, 245, 255))  # small white button
        out = tint.tint(im, "#8d5524")
        self.assertEqual(out.getpixel((100, 120))[:3], (141, 85, 36))
        for xy in [(100, 55), (60, 220), (100, 207), (0, 0), (100, 22)]:
            self.assertEqual(out.getpixel(xy), im.getpixel(xy), xy)


if __name__ == "__main__":
    unittest.main()
