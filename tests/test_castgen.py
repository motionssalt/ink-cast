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
        self.assertEqual(faces.face("smile").tobytes(), faces.face("smile").tobytes())
        self.assertNotEqual(faces.face("smile").tobytes(), faces.face("smile", {"eye_gap": 320}).tobytes())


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
