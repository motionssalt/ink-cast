import json, pathlib, unittest

EPISODES = pathlib.Path(__file__).resolve().parent.parent / "episodes"


class FilmCanvasTest(unittest.TestCase):
    def test_canvas_matches_layout_space(self):
        # Scenes are laid out in canvas pixels; a smaller canvas silently crops the picture.
        for path in EPISODES.glob("*/film.json"):
            film = json.loads(path.read_text())
            self.assertEqual((film["w"], film["h"]), (1920, 1080), path.parent.name)


if __name__ == "__main__":
    unittest.main()
