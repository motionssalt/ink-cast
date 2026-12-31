import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import plan_audit as pa

HEAD = "| t | body | face | hands | voice | sound | camera |\n|---|---|---|---|---|---|---|\n"
MAN = "| id | type | status | shots | path |\n|---|---|---|---|---|\n| keke-interior | location | {} | S01 | {} |\n"


def shot(camera="static", reason="none", hook="key glints", assets="keke-interior", rows=None):
    rows = rows or "| 0.0 | leans in | worry | on seat | none | creak | static |\n| 0.5 | reaches | shock | under seat | none | none | static |\n"
    return (f"## S01 | 1.0s\n- size: close\n- camera: {camera}\n- reason: {reason}\n- location: keke\n- time: dusk\n"
            f"- characters: ada\n- assets: {assets}\n- hook: {hook}\n{HEAD}{rows}")


class Audit(unittest.TestCase):
    ok = MAN.format("created", "world/keke.py")

    def assertFails(self, needle, text, man=None):
        errors = pa.audit(text, man or self.ok)
        self.assertTrue(any(needle in e for e in errors), errors)

    def test_good_plan(self):
        self.assertEqual(pa.audit(shot(), self.ok), [])

    def test_camera_without_reason(self):
        self.assertFails("no stated reason", shot(camera="push"))

    def test_unlisted_interior(self):
        self.assertFails("not in assets.md", shot(assets="car-interior"))

    def test_empty_cell(self):
        self.assertFails("empty or missing", shot(rows="| 0.0 | leans |  | x | none | none | static |\n"))

    def test_gap_and_hook(self):
        self.assertFails("apart", shot(rows="| 0.0 | a | b | c | d | e | static |\n"))
        self.assertFails("no hook", shot(hook="none"))

    def test_unchanged_span(self):
        rows = "".join(f"| {i / 2} | a | b | c | none | none | static |\n" for i in range(10))
        self.assertFails("unchanged", shot(rows=rows).replace("| 1.0s", "| 5.0s"))

    def test_asset_gap(self):
        self.assertEqual(pa.missing_assets(MAN.format("missing", "-")), ["keke-interior"])
        self.assertEqual(pa.missing_assets(self.ok), [])


if __name__ == "__main__":
    unittest.main()
