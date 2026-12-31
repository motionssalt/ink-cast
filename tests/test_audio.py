import os, shutil, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import voice


class Script(unittest.TestCase):
    def test_parse_episode(self):
        root = os.path.join(os.path.dirname(__file__), "..", "episodes", "keke-envelope")
        lines = voice.parse(open(os.path.join(root, "plan", "script.md")).read())
        self.assertGreaterEqual(len(lines), 30)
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



@unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg needed")
class Mix(unittest.TestCase):
    def test_peaky_voice_still_reaches_target(self):
        import numpy as np, qa, sound_synth as s
        with tempfile.TemporaryDirectory() as d:
            t = np.arange(48000 * 6) / 48000
            v = 0.08 * np.sin(2 * np.pi * 220 * t)
            v[::12000] = 0.95  # clicks that hit the peak ceiling
            s.write(d + "/v.wav", v), s.write(d + "/m.wav", 0.2 * np.sin(2 * np.pi * 110 * t))
            s.mix(d + "/v.wav", d + "/m.wav", d + "/o.wav")
            report, problems = qa.check(d + "/o.wav")
            self.assertEqual(problems, [], report)


if __name__ == "__main__":
    unittest.main()
