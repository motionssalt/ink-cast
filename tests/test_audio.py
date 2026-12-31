import os, shutil, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import voice


class Script(unittest.TestCase):
    def test_parse_episode(self):
        root = os.path.join(os.path.dirname(__file__), "..", "episodes", "keke-envelope")
        lines = voice.parse(open(os.path.join(root, "plan", "script.md")).read())
        self.assertGreater(len(lines), 40)
        self.assertEqual({l["who"] for l in lines}, {"NARRATOR", "AMARA", "MAMA", "DAYO", "BABA SULE"})


@unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg needed")
class Qa(unittest.TestCase):
    def test_black_video_fails(self):
        import qa
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "a.mp4")
            subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "color=black:s=64x64:d=4", "-f", "lavfi", "-i",
                            "sine=d=4", "-shortest", p], check=True)
            _, problems = qa.check(p)
            self.assertTrue(any("black" in x for x in problems), problems)
            self.assertTrue(any("loudness" in x for x in problems), problems)


if __name__ == "__main__":
    unittest.main()
