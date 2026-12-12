# Exercise the same offline comparison on fixture commits in both repositories.
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root if (root / "wow_api_diff.py").exists() else root.parent / "environments/wow"))
import wow_api_diff as diff

# region FIXTURES
class DiffTest(unittest.TestCase):
    def test_review(self):
        with tempfile.TemporaryDirectory() as folder:
            repo = Path(folder)
            def git(*args):
                return subprocess.check_output(["git", "-C", folder, "-c", "user.name=Test",
                    "-c", "user.email=test@example.invalid", *args]).decode().strip()
            git("init", "-q")
            docs = repo / diff.DOCS
            docs.mkdir(parents=True)
            addon = repo / "addon"
            addon.mkdir()
            (addon / "use.lua").write_text('local api = C_Test\napi.Old()\nframe:GetFrameStrata()\n"MY_EVENT"\nframe:New()\n')
            def save(v, names):
                (repo / "version.txt").write_text(v)
                items = [f'\t\t{{\n\t\t\tName = "{name}",\n\t\t\tType = "Function",\n\t\t}},\n' for name in names]
                items.append('\t\t{\n\t\t\tName = "Event",\n\t\t\tLiteralName = "MY_EVENT",\n\t\t\tType = "Event",\n\t\t\tVersion = '+v+',\n\t\t},\n')
                items.append('\t\t{\n\t\t\tName = "GroupBuffItem",\n\t\t\tType = "Structure",\n' +
                             ('\t\t\t\t{ Name = "displaySpellID" },\n' if v == "2" else "") + '\t\t},\n')
                (docs / "Test.lua").write_text('\tNamespace = "C_Test",\n' + "".join(items))
                ui = repo / "Interface/Camelot/Test.lua"
                ui.parent.mkdir(exist_ok=True)
                ui.write_text("frame:GetFrameStrata()" + v)
                git("add", ".")
                git("commit", "-qm", v)
                return git("rev-parse", "HEAD")
            base = save("1", ["Old", "Same"])
            target = save("2", ["New", "Same"])
            result = diff.compare(repo, addon, base, target)
            api = {item["name"]: item for item in result["api"]}
            self.assertEqual(api["C_Test.Old"]["status"], "removed")
            self.assertEqual(api["C_Test.Old"]["candidates"], ["use.lua:2"])
            self.assertEqual(api["C_Test.New"]["status"], "added")
            self.assertFalse(api["C_Test.New"]["candidates"])
            self.assertEqual(api["C_Test.New"]["indirect"], ["use.lua:5"])
            self.assertEqual(api["Event"]["candidates"], ["use.lua:4"])
            self.assertEqual(api["GroupBuffItem"]["members"], ["+displaySpellID"])
            self.assertNotIn("C_Test.Same", api)
            self.assertEqual(result["ui"][0]["scope"], "Forever")
            self.assertIn("GetFrameStrata", result["ui"][0]["symbols"])
            self.assertFalse(diff.compare(repo, addon, target, target)["api"])
            with self.assertRaises(ValueError):
                diff.compare(repo, addon, "--help", target)
# endregion FIXTURES

if __name__ == "__main__":
    unittest.main()
