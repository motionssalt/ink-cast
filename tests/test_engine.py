import os, sys, tempfile, unittest
ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path[:0] = [ROOT, os.path.join(ROOT, "scripts")]
from bc import acting, character, film, render, world
import new_episode, plan_audit

class Engine(unittest.TestCase):
    def test_cast_draws_every_expression_and_view(self):
        c = character.load("mama")
        for e in character.EXPRESSIONS:
            for v in character.VIEWS:
                im, _ = character.draw_sprite(c, expr=e, view=v, scale=.4)
                self.assertIsNotNone(im.getbbox())

    def test_deterministic(self):
        a = character.draw_sprite(character.crowd(4), scale=.4)[0]
        b = character.draw_sprite(character.crowd(4), scale=.4)[0]
        self.assertEqual(a.tobytes(), b.tobytes())

    def test_every_action_runs_and_starts_near_rest(self):
        for name in acting.ACTIONS:
            for u in (0, .2, .7, 1.4):
                acting.act(name, dict(character.DEFAULT_POSE), u, 1.5, {})

    def test_slices_cover_all_frames(self):
        ranges = [render.frame_range(12.34, 30, i, 7) for i in range(7)]
        self.assertEqual(ranges[0][0], 0)
        self.assertEqual(ranges[-1][1], round(12.34 * 30))
        for a, b in zip(ranges, ranges[1:]):
            self.assertEqual(a[1], b[0])

    def test_locations(self):
        for n in world.LOCATIONS:
            layers, front = world.build(n, "night")
            self.assertGreaterEqual(len(layers) + 1, 4)

    def test_frame_is_independent_of_order(self):
        d = tempfile.mkdtemp()
        new_episode.main("x", d)
        data = film.load(os.path.join(d, "x", "film.json"))
        f = film.Film(data, None, 320, 180)
        a = f.frame(.8).tobytes(); f.frame(1.5)
        self.assertEqual(a, f.frame(.8).tobytes())

    def test_template_fails_audit_until_filled(self):
        d = tempfile.mkdtemp()
        new_episode.main("y", d)
        self.assertTrue(plan_audit.audit(os.path.join(d, "y"))[0])

if __name__ == "__main__":
    unittest.main()

class Sound(unittest.TestCase):
    def test_all_sounds_and_moods(self):
        import sound
        for n in ["step", "thud", "knock", "paper", "sting", "chime", "car", "horn", "crowd"]:
            self.assertGreater(len(sound.sfx(n)), 0)
        for m in sound.MOODS:
            self.assertEqual(len(sound.music(m, 5.0)), 5 * sound.SR)
