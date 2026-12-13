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

        self.tracker = self.root / 'retail_compatibility.md'
        self.changes = self.root / 'scratch/retail_changes.json'
        self.notes = ("# Retail\n<!-- retail-status:start -->\nold\n<!-- retail-status:end -->\n"
                      "- [ ] **R1** Pending\n- [x] **R2** Resolved\n")
        self.tracker.write_bytes(self.notes.encode())
        for key, path in (("TRACKER", self.tracker), ("CHANGES", self.changes), ("CACHE", self.root / "cache")):
            override = patch.object(review, key, path)
            override.start()
            self.addCleanup(override.stop)

    def test_replays_keep_manual_notes_and_only_latest_comparison(self):
        state = dict(sourceCommit='a'*40, sourceVersion='12.1.7.1',
                     sourceInterface=120107, refreshedAtUtc='2026-12-12')
        output = "unstructured"
        def fake(*cmd):
            return json.dumps(dict(status="current", message=output)) if "-AsJson" in cmd else output
        with patch.object(review, "run", fake), patch.object(review, "library", return_value="ok"), \
                patch.object(review, "reference", return_value=(state, dict(wrapperHash="hash"), True)), \
                patch.object(review, "git", return_value=b'a'*40), \
                patch.object(review, "read", side_effect=lambda p: dict(reviewed='a'*40, previous='b'*40, libraries=[])), \
                patch.object(review, "versions", return_value="00.24.01"), \
                patch.object(review, "compare") as compare, redirect_stdout(io.StringIO()):
            for build in ('12.1.7.1', '12.1.8.2'):
                state['sourceVersion'] = build
                compare.return_value = dict(before=dict(version='12.1.5', commit='b'*40),
                                            after=dict(version=build, commit='a'*40), api=[], ui=[])
                self.assertEqual(review.main(SimpleNamespace(offline=True, base=None)), 0)
            previous = self.tracker.read_bytes()
            state['refreshedAtUtc'] = '2027-01-01'
            output = ""
            with patch.object(review, "replace_file", wraps=review.replace_file) as write:
                self.assertEqual(review.main(SimpleNamespace(offline=False, base=None)), 0)
                self.assertEqual([call.args[0] for call in write.call_args_list], [self.changes])
            self.assertEqual(self.tracker.read_bytes(), previous)
        current = self.tracker.read_bytes().decode()
        self.assertTrue(current.startswith(self.notes.split('old')[0]))
        self.assertTrue(current.endswith(self.notes.split('old')[1]))
        self.assertIn('12.1.8.2', current)
        self.assertEqual(current.count('aaaaaaaa'), 1)
        self.assertNotIn('2026-12-12', current)
        self.assertTrue(review.read(self.changes)['passed'])
        self.assertEqual(review.read(self.changes)['annotations']['wrapperHash'], 'hash')
        self.assertNotIn('12.1.7.1', current)
        self.assertEqual(review.read(self.changes)['after']['version'], '12.1.8.2')
        self.assertEqual(list(self.changes.parent.iterdir()), [self.changes])

    def test_malformed_markers_preserve_notes(self):
        for text in ("manual only", self.notes * 2, "<!-- retail-status:end --><!-- retail-status:start -->"):
            self.tracker.write_bytes(text.encode())
            with self.assertRaises(ValueError):
                review.update_status(self.tracker, ['replacement'])
            self.assertEqual(self.tracker.read_bytes(), text.encode())

    def test_metadata(self):
        (self.root / "LsTweeks.toc").write_text("## Interface: 120100, 120107\n## Version: 01.00.00\n")
        (self.root / "CHANGELOG.md").write_text("## 01.00.00 - date\n")
        record = self.root / "release_tests_asrun.md"
        record.write_text("Release version: 01.00.00")
        self.assertIn("120107", review.versions(self.root, 120107, True))
        with self.assertRaisesRegex(ValueError, "undeclared"):
            review.versions(self.root, 120108, False)
        record.write_text("Release version: 00.00.01")
        with self.assertRaisesRegex(ValueError, "as-run"):
            review.versions(self.root, 120107, True)

    def test_library_channel(self):
        alpha = '<tr><div title="Alpha"></div><a data-name="v3"></a></tr>'
        release = '<tr><div title="Release"></div><a data-name="v2"></a></tr>'
        self.assertEqual(review.stable(alpha + release), "v2")
        with self.assertRaises(ValueError):
            review.stable(alpha)

    def test_failed_refresh_independent_checks(self):
        calls = []
        def fake(*cmd):
            calls.append(" ".join(map(str, cmd)))
            if "sync_wow_api_reference" in calls[-1]:
                raise RuntimeError("unavailable")
            return '{"status":"current","message":"wording can change"}' if "-AsJson" in cmd else "unstructured"
        self.changes.parent.mkdir()
        self.changes.write_text('{"old":true}')
        with patch.object(review, "run", fake), \
                patch.object(review, "library", return_value="ok"), redirect_stdout(io.StringIO()):
            self.assertEqual(review.main(SimpleNamespace(offline=False, base=None)), 1)
        calls = "\n".join(calls)
        self.assertIn("--refresh", calls)
        self.assertNotIn("--accept-review", calls)
        self.assertIn("check_fast", calls)
        self.assertNotIn("run_luals", calls)
        self.assertIn("error", review.read(self.changes))
        self.assertEqual(self.tracker.read_bytes(), self.notes.encode())
        self.assertEqual(list(self.changes.parent.iterdir()), [self.changes])

    def test_offline_no_fetch(self):
        calls = []
        def fake(*cmd):
            calls.append(" ".join(map(str, cmd)))
            return '{"status":"current","message":"wording can change"}' if "-AsJson" in cmd else "unstructured"
        with patch.object(review, "run", fake), \
                patch.object(review, "reference", side_effect=ValueError("stale")), redirect_stdout(io.StringIO()):
            self.assertEqual(review.main(SimpleNamespace(offline=True, base=None)), 1)
        for forbidden in ("curl.exe", "--refresh", "sync_wow_api_reference", "accept-review"):
            self.assertNotIn(forbidden, "\n".join(calls))
# endregion REVIEW

if __name__ == "__main__":
    unittest.main()
