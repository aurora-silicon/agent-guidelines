"""Exercise the command in disposable repositories with independent histories."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


TOOL = Path(__file__).resolve().with_name('aurora-upstream')


class UpstreamTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.repo = Path(tmp.name)
        self.env = {k: v for k, v in os.environ.items()
                    if not k.startswith(('GIT_', 'AURORA_UPSTREAM_'))}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
        self.git('init', '-q', '-b', 'upstream')
        self.git('config', 'user.name', 'Test')
        self.git('config', 'user.email', 'test@example.org')
        (self.repo / 'mm').mkdir()
        self.root = self.change('base', 'initial')
        self.up = self.change('fixed', 'fix')
        self.git('switch', '-qc', 'topic', self.root)
        self.pick = self.change('fixed', f'other title\n\n(cherry picked from commit {self.up})')

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.repo,
                                       text=True, env=self.env).strip()

    def change(self, content, subject):
        (self.repo / 'mm/a file').write_text(content + '\n')
        self.git('add', '.')
        self.git('commit', '-qm', subject)
        return self.git('rev-parse', 'HEAD')

    def run_tool(self, *args, cwd=None, success=True):
        result = subprocess.run([TOOL, '--base', 'upstream', *args],
                                cwd=cwd or self.repo, env=self.env,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)
        return result.stdout

    def test_import_and_revert(self):
        self.change('base', 'revert')
        out = self.run_tool('imports', '--since', self.root, 'mm')
        self.assertIn(f'source={self.up} upstream={self.up[:12]}', out)
        self.assertIn('matching patches: 1.', out)
        self.assertIn('+base', self.run_tool('diff', 'mm/a file'))

    def test_source_marker_alone_is_not_a_match(self):
        out = self.run_tool('imports', 'mm')
        self.assertIn(f'source={self.up}', out)
        self.assertIn('matching patches: 0.', out)

    def test_repeated_downstream_patch(self):
        self.change('base', 'revert')
        reapplied = self.change('fixed', 'restore')
        out = self.run_tool('imports', 'mm')
        self.assertIn('downstream=' + reapplied[:12], out)
        self.assertIn('downstream=' + self.pick[:12], out)

    def test_only_committed_contents(self):
        self.change('downstream', 'change')
        (self.repo / 'mm/a file').write_text('staged\n')
        self.git('add', '.')
        (self.repo / 'mm/a file').write_text('untracked edit\n')
        before = self.git('status', '--porcelain')
        out = self.run_tool('diff', 'mm')
        self.assertIn('+downstream', out)
        self.assertNotIn('staged', out)
        self.assertNotIn('untracked edit', out)
        self.assertEqual(before, self.git('status', '--porcelain'))

    def test_review_from_subdirectory(self):
        self.change('new code', 'second')
        out = self.run_tool('review', '--target', 'upstream', cwd=self.repo / 'mm')
        self.assertIn('other title', out)
        self.assertIn('second', out)
        self.assertEqual(out.count('mm/a file'), 2)

    def test_side_history_hidden_by_merge(self):
        self.git('switch', '-qc', 'side')
        side = self.change('temporary', 'temporary fix')
        self.git('switch', '-q', 'topic')
        repeat = self.change('temporary', 'second copy')
        self.git('merge', '-q', '--no-ff', '--no-edit', 'side')
        out = self.run_tool('imports', 'mm')
        self.assertIn('downstream=' + side[:12], out)
        self.assertIn('downstream=' + repeat[:12], out)

    def test_stable_and_annotated_sources(self):
        self.git('config', 'log.showSignature', 'true')
        sha = self.change('backport', f'fix\n\n[ Upstream commit {self.up} ]\n'
                          f'commit {self.root} upstream.\n'
                          f'(cherry picked from commit {self.pick} in topic)')
        out = self.run_tool('imports', '--since', self.root, 'mm')
        self.assertIn(f'{sha[:12]} source={self.up},{self.root},{self.pick}', out)
        self.assertIn('Commits with source markers: 2.', out)

    def test_invalid_revision(self):
        self.run_tool('review', 'missing-commit', success=False)


if __name__ == '__main__':
    unittest.main()
