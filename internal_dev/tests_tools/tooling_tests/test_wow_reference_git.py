# Exercise the real updater with a local remote and disposable annotation checkouts.
import hashlib
import json
import shutil
from pathlib import Path
import subprocess
import tempfile
import unittest

here = Path(__file__).resolve().parents[1]
tools = here if (here / 'sync_wow_api_reference.ps1').exists() else here.parent / 'environments/wow'
sync = tools / 'sync_wow_api_reference.ps1'
wrapper = tools / ('wow_generate_annotations.lua' if tools != here else 'lua_checks/kethos/generate_annotations.lua')

# region FIXTURES
def git(repo, *args):
    return subprocess.check_output(['git', '-C', repo, '-c', 'user.name=Test',
        '-c', 'user.email=fixture@example.invalid', *args], text=True).strip()


def commit(origin, version):
    (origin / 'version.txt').write_text(version)
    git(origin, 'add', '.')
    git(origin, 'commit', '-qm', version)
    return git(origin, 'rev-parse', 'HEAD')


def annotations(cache, origin, sha):
    for name in ('ketho-live', 'framexml-annotations-live'):
        git(cache, 'clone', '-q', str(origin), name)
    core = cache / 'ketho-live/Annotations/Core'
    for file in ('Blizzard_APIDocumentationGenerated/CooldownViewerDocumentation.lua', 'Data/Enum.lua', 'Blizzard_APIDocumentationGenerated/UnitAuraDocumentation.lua'):
        path = core / file
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(sha)
    (cache / 'blizzard-interface-resources-live').mkdir()
    subprocess.run(['pwsh.exe', '-NoProfile', '-Command',
                    'New-Item -ItemType Junction -Path ketho-live/wow-ui-source -Target (Resolve-Path live) -ErrorAction Stop | Out-Null'],
                   cwd=cache, check=True)
    (cache / 'annotation-state-live.json').write_text(json.dumps(dict(schemaVersion=2, channel='live',
        sourceCommit=sha, generatorCommit=sha, frameXmlCommit=sha, blizzardResourcesCommit=sha,
        wrapperHash=hashlib.sha256(wrapper.read_bytes()).hexdigest(), corePath=str(core),
        frameXmlPath=str(cache / 'framexml-annotations-live'), sourceInterfacePath=str(cache / 'live/Interface'))))
# endregion FIXTURES

# region LIFECYCLE
class WorktreeTest(unittest.TestCase):
    def test_annotation_sources(self):
        for branch in ('live', 'ptr'):
            result = subprocess.check_output(['pwsh.exe', '-NoProfile', '-Command',
                f". '{tools / 'wow_reference_git.ps1'}'; Get-WowAnnotationSources {branch} | ConvertTo-Json"])
            sources = json.loads(result)
            self.assertEqual(sources['generatorCommit']['Branch'], 'master')
            for key in ('frameXmlCommit', 'blizzardResourcesCommit'):
                self.assertEqual(sources[key]['Branch'], branch)

    def test_annotation_options_from_standalone_copy(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            origin = root / 'origin'
            git(root, 'init', '-q', '-b', 'live', str(origin))
            commit(origin, '12.1.7.1')
            scripts = root / 'internal_dev/tests_tools'
            scripts.mkdir(parents=True)
            for name in (sync.name, 'wow_reference_sync.ps1', 'wow_reference_git.ps1'):
                shutil.copy(tools / name, scripts)
            options = []
            extra = ''
            foundation = tools != here
            if foundation:
                shutil.copy(tools / 'wow_tool_paths.ps1', scripts)
                extra = ', [string]$Root, [string]$WslDistribution, [string]$ToolchainDirectory'
                options = ['-Root', root, '-WslDistribution', 'Test distro', '-ToolchainDirectory', 'Test tools']
            (scripts / 'sync_wow_annotations.ps1').write_text(
                '[CmdletBinding()]\nparam([string]$Channel, [string]$CacheDirectory, [string]$SourceDirectory'
                + extra + ')\n$PSBoundParameters | ConvertTo-Json | Set-Content -LiteralPath '
                + '(Join-Path $CacheDirectory "arguments.json")\nexit 0\n')
            (root / 'Fixture.toc').write_text('## Interface: 120107\n')
            subprocess.run(['pwsh.exe', '-NoProfile', '-File', scripts / sync.name, *options,
                            '-SourceRepository', origin.as_uri(), '-TocFile', 'Fixture.toc',
                            '-CacheDirectory', 'test cache'], cwd=root, check=True, stdout=subprocess.PIPE)
            cache = root / 'test cache'
            args = json.loads((cache / 'arguments.json').read_text(encoding='utf8'))
            self.assertEqual(args['Channel'], 'live')
            self.assertEqual(Path(args['CacheDirectory']), cache)
            self.assertEqual(Path(args['SourceDirectory']), cache / 'live')
            if foundation:
                self.assertEqual(Path(args['Root']), root)
                self.assertEqual(args['WslDistribution'], 'Test distro')
                self.assertEqual(args['ToolchainDirectory'], 'Test tools')
            else:
                self.assertEqual(set(args), {'Channel', 'CacheDirectory', 'SourceDirectory'})

    def test_lifecycle(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            origin, cache = root / 'remote', root / 'cache'
            stage = cache / 'candidate-live'
            live = cache / 'live'
            toc = root / 'Test.toc'
            toc.write_text('## Interface: 120105, 120107\n')
            git(root, 'init', '-q', '-b', 'live', str(origin))
            first = commit(origin, '12.1.5.1')
            accepted = commit(origin, '12.1.5.2')
            git(root, 'clone', '-q', '--depth', '1', origin.as_uri(), str(live))
            annotations(cache, origin, accepted)
            def update(*args, fail=False):
                proc = subprocess.run(['pwsh.exe', '-NoProfile', '-File', sync,
                    '-SourceRepository', origin.as_uri(), '-TocFile', toc, '-CacheDirectory', cache,
                    '-SkipAnnotations', *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                self.assertEqual(proc.returncode, int(fail), proc.stdout)
                return proc.stdout
            update()
            self.assertEqual(git(live, 'rev-parse', '--is-shallow-repository'), 'false')
            self.assertEqual(git(live, 'show', first + ':version.txt'), '12.1.5.1')
            original = (cache / 'sync-state-live.json').read_bytes()
            candidate = commit(origin, '12.1.7.3')
            update()
            self.assertEqual(git(stage/'live', 'rev-parse', 'HEAD'), candidate)
            self.assertEqual(git(live, 'rev-parse', 'HEAD'), accepted)
            self.assertEqual((cache / 'sync-state-live.json').read_bytes(), original)
            hotfix = commit(origin, '12.1.7.4')
            (stage / 'live/local.txt').write_text('preserve')
            self.assertIn('clean, detached', update(fail=True))
            (stage / 'live/local.txt').unlink()
            update()
            self.assertEqual(git(stage/'live', 'rev-parse', 'HEAD'), hotfix)
            self.assertEqual(git(live, 'rev-parse', 'HEAD'), accepted)
            annotations(stage, origin, hotfix)
            self.assertIn('Candidate changed', update('-Accept', candidate, fail=True))
            toc.write_text('## Interface: 120105\n')
            self.assertIn('declared TOC', update('-Accept', hotfix, fail=True))
            toc.write_text('## Interface: 120105, 120107\n')
            self.assertEqual((cache/'ketho-live/Annotations/Core/Data/Enum.lua').read_text(), accepted)
            # Simulate Git refusing the final fast-forward after the annotation swap.
            lock = live / '.git/index.lock'
            lock.touch()
            try:
                self.assertIn('Accepted entries restored', update('-Accept', hotfix, fail=True))
            finally:
                lock.unlink()
            self.assertEqual(git(live, 'rev-parse', 'HEAD'), accepted)
            self.assertEqual((cache / 'sync-state-live.json').read_bytes(), original)
            self.assertEqual((cache/'ketho-live/Annotations/Core/Data/Enum.lua').read_text(), accepted)
            self.assertEqual((stage/'ketho-live/wow-ui-source').resolve(), (stage/'live').resolve())
            update('-Accept', hotfix)
            self.assertEqual(git(live, 'rev-parse', 'HEAD'), hotfix)
            self.assertFalse((stage / 'live').exists())
            self.assertEqual((cache/'ketho-live/Annotations/Core/Data/Enum.lua').read_text(), hotfix)
            self.assertEqual((cache/'ketho-live/wow-ui-source').resolve(), live.resolve())
            receipt = json.loads((cache / 'annotation-state-live.json').read_text())
            self.assertEqual(Path(receipt['corePath']), cache/'ketho-live/Annotations/Core')
            self.assertEqual(receipt['sourceCommit'], hotfix)
            self.assertEqual(git(live, 'worktree', 'list').count('[live]'), 1)
# endregion LIFECYCLE

if __name__ == '__main__':
    unittest.main()
