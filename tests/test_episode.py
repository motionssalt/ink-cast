import json, os, sys, unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path[:0] = [os.path.join(ROOT, "scripts"), os.path.join(ROOT, "world"), os.path.join(ROOT, "castgen")]
import build_shots, faces, plan_audit, props, sfx

EP = os.path.join(ROOT, "episodes", "keke-envelope")


def read(*p):
    with open(os.path.join(EP, *p), encoding="utf-8") as f:
        return f.read()


class Episode(unittest.TestCase):
    def test_plan_passes_audit_and_matches_its_source(self):
        shots, manifest = read("plan", "shots.md"), read("plan", "assets.md")
        self.assertEqual(plan_audit.audit(shots, manifest), [])
        md, assets = build_shots.build(read("plan", "shots_src.txt"), json.loads(read("lines.json")))
        self.assertEqual(md, shots, "run scripts/build_shots.py")
        self.assertEqual(build_shots.manifest(assets, build_shots.made_assets(ROOT)), manifest)

    def test_shots_cover_the_voice_and_use_real_expressions(self):
        shots = build_shots.parse(read("plan", "shots_src.txt"))
        lines = json.loads(read("lines.json"))
        self.assertGreaterEqual(shots[-1]["end"], lines[-1]["end"])
        for s in shots:
            for beat in s["beats"]:
                self.assertTrue(s["start"] <= beat[0] < s["end"], (s["id"], beat[0]))
                for part in beat[2].split(", "):
                    self.assertIn(part.split()[-1], faces.EXPRESSIONS, (s["id"], part))

    def test_only_cast_is_missing(self):
        self.assertEqual(plan_audit.missing_assets(read("plan", "assets.md")),
                         ["cast_amara", "cast_baba_sule", "cast_dayo", "cast_mama"])


class Assets(unittest.TestCase):
    def test_props_and_sets_draw(self):
        for name, fn in props.ASSETS.items():
            im = fn()
            self.assertIsNotNone(im.getchannel("A").getbbox(), name)
            self.assertEqual(im.size, (640, 640) if name.startswith("prop") else
                             (900, 700) if name.startswith("veh") else (1920, 1080), name)

    def test_interior_front_leaves_the_middle_clear(self):
        self.assertEqual(props.interior_front("int_keke").getpixel((960, 540))[3], 0)

    def test_sounds_are_audible_unclipped_and_repeatable(self):
        for name in sfx.SOUNDS:
            a = sfx.make(name)
            self.assertTrue(8000 < abs(a.astype(int)).max() < 32000, name)
            self.assertTrue((a == sfx.make(name)).all(), name)


if __name__ == "__main__":
    unittest.main()
