# Validate project review boundaries without network, WSL or addon writes.
from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import review_retail as review

# region REVIEW
class RetailTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def test_draft_preserves_review(self):
        template = "review_template.md"
        (self.root / template).write_bytes((review.REVIEWS / template).read_bytes())
        draft = review.create_review(self.root, "12.1.7.1", "before", "after", "3 added")
        self.assertEqual(draft.name, "wow_12_1_7.md")
        self.assertIn("3 added", draft.read_text(encoding="utf-8"))
        draft.write_text("handwritten findings")
        review.create_review(self.root, "12.1.7.2", "before", "later", "4 added")
        self.assertEqual(draft.read_text(), "handwritten findings")

    def test_metadata(self):
        (self.root / "LsTweeks.toc").write_text("## Interface: 120100, 120107\n## Version: 01.00.00\n")
        (self.root / "CHANGELOG.md").write_text("## 01.00.00 - date\n")
        record = self.root / "release_tests_asrun.md"
        record.write_text("Release version: 01.00.00")
        self.assertIn("120107", review.versions(self.root, 120107))
        with self.assertRaisesRegex(ValueError, "undeclared"):
            review.versions(self.root, 120108)
        record.write_text("Release version: 00.00.01")
        with self.assertRaisesRegex(ValueError, "as-run"):
            review.versions(self.root, 120107)

    def test_library_channel(self):
        alpha = '<tr><div title="Alpha"></div><a data-name="v3"></a></tr>'
        release = '<tr><div title="Release"></div><a data-name="v2"></a></tr>'
        self.assertEqual(review.stable(alpha + release), "v2")
        with self.assertRaises(ValueError):
            review.stable(alpha)

    def test_stale_receipt(self):
        for name in ["sync", "annotation"]:
            (self.root / f"{name}-state-live.json").write_text(json.dumps(
                dict(channel="live", sourceCommit=name)))
        with self.assertRaisesRegex(ValueError, "receipts differ"):
            review.reference(self.root)

    def test_failed_refresh_independent_checks(self):
        calls = []
        def fake(*cmd):
            calls.append(" ".join(map(str, cmd)))
            if "sync_wow_api_reference" in calls[-1]:
                raise RuntimeError("unavailable")
            return "Foundation update check: current.\nOK\nOK"
        (self.root / "changes.json").write_text('{"old":true}')
        with patch.object(review, "OUTPUT", self.root), patch.object(review, "run", fake), \
                patch.object(review, "library", return_value="ok"), redirect_stdout(io.StringIO()):
            self.assertEqual(review.main(SimpleNamespace(offline=False, base=None)), 1)
        calls = "\n".join(calls)
        self.assertIn("--refresh", calls)
        self.assertNotIn("--accept-review", calls)
        self.assertIn("check_fast", calls)
        self.assertNotIn("run_luals", calls)
        self.assertEqual(review.read(self.root / "changes.json"), {"old": True})
        reports = list(self.root.glob("*Z/changes.json"))
        self.assertEqual(len(reports), 1)
        self.assertIn("error", review.read(reports[0]))
        self.assertTrue(reports[0].with_name("summary.txt").is_file())

    def test_offline_no_fetch(self):
        calls = []
        def fake(*cmd):
            calls.append(" ".join(map(str, cmd)))
            return "Foundation update check: current.\nOK\nOK"
        with patch.object(review, "OUTPUT", self.root), patch.object(review, "run", fake), \
                patch.object(review, "reference", side_effect=ValueError("stale")), redirect_stdout(io.StringIO()):
            self.assertEqual(review.main(SimpleNamespace(offline=True, base=None)), 1)
        for forbidden in ("curl.exe", "--refresh", "sync_wow_api_reference", "accept-review"):
            self.assertNotIn(forbidden, "\n".join(calls))
# endregion REVIEW

if __name__ == "__main__":
    unittest.main()
