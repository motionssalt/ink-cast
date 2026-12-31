import os, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import guard


class Guard(unittest.TestCase):
    def run_on(self, name, data, ccs=None):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True)
            p = os.path.join(d, name)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w") as f:
                f.write(data)
            return guard.check(d, ccs)

    def test_blocks_mark(self):
        self.assertTrue(self.run_on("a.js", "// " + guard.MARK))

    def test_blocks_secret(self):
        self.assertTrue(self.run_on("a.txt", "sv_" + "a" * 40))

    def test_blocks_copied_package_file(self):
        with tempfile.TemporaryDirectory() as c:
            with open(os.path.join(c, "engine.js"), "w") as f:
                f.write("x" * 500)
            self.assertTrue(self.run_on("world/copy.js", "x" * 500, c))

    def test_allows_clean(self):
        self.assertEqual(self.run_on("a.py", "print(1)"), [])


if __name__ == "__main__":
    unittest.main()
