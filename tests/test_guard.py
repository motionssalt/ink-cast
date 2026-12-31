import os, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import guard

class Guard(unittest.TestCase):
    def repo(self, files):
        d = tempfile.mkdtemp()
        subprocess.run(["git", "init", "-q", d], check=True)
        for n, c in files.items():
            os.makedirs(os.path.dirname(os.path.join(d, n)) or d, exist_ok=True)
            open(os.path.join(d, n), "w").write(c)
        return d

    def test_clean(self):
        self.assertEqual(guard.check(self.repo({"a.py": "print(1)"})), [])

    def test_mark(self):
        self.assertTrue(guard.check(self.repo({"x.js": "// " + guard.MARK})))

    def test_secret(self):
        self.assertTrue(guard.check(self.repo({"x.txt": "sv_" + "a1" * 24})))

    def test_path(self):
        self.assertTrue(guard.check(self.repo({"sfx/a.txt": "x"})))
        self.assertTrue(guard.check(self.repo({"ccs2/steve.json": "{}"})))

    def test_copied_ccs_file(self):
        pkg = tempfile.mkdtemp()
        open(os.path.join(pkg, "engine.js"), "w").write("z" * 500)
        self.assertTrue(guard.check(self.repo({"mine.js": "z" * 500}), pkg))

if __name__ == "__main__":
    unittest.main()
