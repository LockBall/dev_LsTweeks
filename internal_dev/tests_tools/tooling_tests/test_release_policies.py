"""Offline behavior tests; fixtures live only in repository-owned scratch."""
import argparse
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / 'environments/wow/check_release_policies.py'
if not SCRIPT.exists():
    SCRIPT = ROOT / 'internal_dev/tests_tools/packaging/check_release_policies.py'
spec = importlib.util.spec_from_file_location('policies', SCRIPT)
policies = importlib.util.module_from_spec(spec)
spec.loader.exec_module(policies)

class PolicyTests(unittest.TestCase):
    def setUp(self):
        # Both source layouts resolve their own repository root explicitly.
        root = ROOT
        scratch = root / 'internal_dev/scratch'
        scratch.mkdir(parents=True, exist_ok=True)
        self.root = Path(tempfile.mkdtemp(prefix='policy-test-', dir=scratch))
        self.addCleanup(shutil.rmtree, self.root)

    def run_check(self, refresh=False, accept=None, fetch=None):
        with contextlib.redirect_stdout(io.StringIO()):
            return policies.run(argparse.Namespace(root=str(self.root), refresh=refresh, accept_review=accept), fetch)

    def page(self, url):
        return '<nav>variable navigation</nav><div class="article-body"><p>' + ('Official policy statement. ' * 30) + '</p></div>'

    def test_refresh_review_change_failure_and_offline(self):
        self.assertEqual(self.run_check(), 1)
        self.assertFalse((self.root / 'internal_dev').exists())
        self.assertEqual(self.run_check(refresh=True, fetch=self.page), 1)
        receipt, latest, reviewed = policies.paths(self.root)
        self.assertNotIn(b'\r\n', latest.read_bytes())
        token = policies.fingerprint(policies.read(latest)['pages'])
        self.assertFalse(receipt.exists())
        with self.assertRaises(ValueError):
            self.run_check(accept='wrong')
        self.assertEqual(self.run_check(accept=token), 0)
        self.assertNotIn(b'\r\n', receipt.read_bytes())
        before = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        self.assertEqual(self.run_check(), 0)
        self.assertEqual(before, {p: p.read_bytes() for p in before})
        self.assertEqual(self.run_check(refresh=True, fetch=lambda u: self.page(u).replace('statement', 'requirement')), 1)
        self.assertEqual(policies.read(receipt)['fingerprint'], token)
        def failed(url):
            raise OSError('offline fixture')
        self.assertEqual(self.run_check(refresh=True, fetch=failed), 1)
        with self.assertRaises(ValueError):
            self.run_check(accept=token)
        self.assertEqual(policies.read(receipt)['fingerprint'], token)

    def test_normalization_and_invalid_page(self):
        self.assertEqual(policies.normalize(self.page('')), policies.normalize(self.page('').replace('variable navigation', 'new menu')))
        with self.assertRaises(ValueError):
            policies.normalize('<html>access denied</html>')
        self.assertEqual(policies.normalize(self.page('')), policies.normalize(self.page('').replace('<p>', '<br/><p>')))
        self.assertNotEqual(policies.normalize(self.page('').replace('<p>', '<p><a href="old">link</a>')), policies.normalize(self.page('').replace('<p>', '<p><a href="new">link</a>')))
        self.assertNotIn('injected', policies.normalize(self.page('').replace('<p>', '<script>injected</script><p>')))

    def test_age_is_informational_and_source_change_blocks(self):
        self.run_check(refresh=True, fetch=self.page)
        _, latest, _ = policies.paths(self.root)
        data = policies.read(latest)
        data['checkedAt'] = '2000-01-01T00:00:00+00:00'
        policies.write(latest, data)
        self.assertEqual(self.run_check(accept=policies.fingerprint(data['pages'])), 0)
        self.assertEqual(self.run_check(), 0)
        data['pages']['moderation']['url'] = 'https://example.invalid/'
        policies.write(latest, data)
        self.assertEqual(self.run_check(), 1)

if __name__ == '__main__':
    unittest.main()
