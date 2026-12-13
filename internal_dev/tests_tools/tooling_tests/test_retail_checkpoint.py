# Test the project checkpoint in an isolated repository with an offline Git origin.
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from test_wow_reference_git import annotations, commit, git, tools, wrapper


class CheckpointTest(unittest.TestCase):
    def test_new_install_and_promotion(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            remote = root / 'origin'
            git(root, 'init', '-q', '-b', 'live', str(remote))
            old = commit(remote, '12.1.5.2')
            new = commit(remote, '12.1.7.4')
            app = root / 'internal_dev'
            scripts = app / 'tests_tools'
            scripts.mkdir(parents=True)
            uri = remote.as_uri()
            sync = scripts / 'sync_wow_api_reference.ps1'
            shutil.copy(tools / sync.name, scripts)
            engine = scripts / 'wow_reference_sync.ps1'
            source = (tools / engine.name).read_text(encoding='utf8')
            remote_url = 'https://github.com/Gethe/wow-ui-source.git'
            self.assertEqual(source.count(remote_url), 1)
            engine.write_text(source.replace(remote_url, uri), encoding='utf8')
            shutil.copy(tools / 'wow_reference_git.ps1', scripts)
            shutil.copy(tools.parent / 'check_wow_update.ps1', app)
            local_wrapper = scripts / wrapper.relative_to(tools)
            local_wrapper.parent.mkdir(parents=True)
            shutil.copy(wrapper, local_wrapper)
            pin = app / 'working_docs/update_reviews/reviewed_sources.json'
            pin.parent.mkdir(parents=True)
            pin.write_text(json.dumps(dict(previous='0'*40, reviewed=old)))
            toc = root / 'LsTweeks/LsTweeks.toc'
            toc.parent.mkdir()
            toc.write_text('## Interface: 120105, 120107\n')
            cache = scripts / '.wow-api-source'
            subprocess.run(['pwsh.exe','-NoProfile','-File',sync,'-SkipAnnotations'], check=True,
                           stdout=subprocess.PIPE)
            self.assertEqual(git(cache/'live','rev-parse','HEAD'), old)
            self.assertEqual(git(cache/'candidate-live/live','rev-parse','HEAD'), new)
            self.assertEqual(json.loads(pin.read_text())['reviewed'], old)
            annotations(cache/'candidate-live', remote, new)
            accept = ['pwsh.exe','-NoProfile','-File',app/'check_wow_update.ps1','-Accept',new]
            validated = json.loads(subprocess.check_output(['pwsh.exe', '-NoProfile', '-File', sync, '-ValidateOnly']))
            self.assertTrue(validated['declared'])
            comparison = app/'scratch/retail_changes.json'
            comparison.parent.mkdir()
            inputs = validated['annotations']
            for key in ('wrapperHash', 'blizzardResourcesCommit', 'generatorCommit', 'frameXmlCommit'):
                comparison.write_text(json.dumps(dict(candidate=True, passed=True, annotations={**inputs, key: '0'*len(inputs[key])})))
                rejected = subprocess.run(accept, capture_output=True, text=True)
                self.assertNotEqual(rejected.returncode, 0)
                self.assertIn('Unreviewed candidate input', rejected.stderr + rejected.stdout)
                self.assertEqual(git(cache/'live','rev-parse','HEAD'), old)
            comparison.write_text(json.dumps(dict(candidate=True, passed=True, annotations=inputs)))
            lock = cache/'live/.git/index.lock'
            lock.touch()
            try:
                failed = subprocess.run(accept, capture_output=True, text=True)
                self.assertNotEqual(failed.returncode, 0)
                self.assertIn('Accepted entries restored', failed.stderr + failed.stdout)
                self.assertEqual(json.loads(pin.read_text())['reviewed'], old)
            finally:
                lock.unlink()
            subprocess.run(accept, check=True, stdout=subprocess.PIPE)
            self.assertFalse((cache/'candidate-live/live').exists())
            self.assertEqual(json.loads(pin.read_text()), dict(previous=old, reviewed=new))
            self.assertEqual(git(cache/'live','rev-parse','HEAD'), new)


if __name__ == '__main__':
    unittest.main()
