import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]

class ReportTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.html = self.folder / 'chat-index-demo.html'
        self.patch = json.loads((ROOT / 'examples/demo.json').read_text('utf8'))

    def write(self, ok=True):
        f = self.folder / 'patch.json'
        f.write_text(json.dumps(self.patch), encoding='utf8')
        r = subprocess.run([sys.executable, ROOT / 'chat-index/scripts/report.py', self.folder, f],
                           env=dict(os.environ, CODEX_THREAD_ID='demo', PYTHONUTF8='1'),
                           capture_output=True)
        self.assertEqual(r.returncode == 0, ok, r.stderr)
        return self.html.read_bytes()

    def test_update(self):
        first = self.write()
        self.assertEqual(first, self.write())
        self.assertEqual(first.count(b'class="resume"'), 2)
        task = dict(self.patch['tasks'][0], status='已完成')
        self.patch.update(cursor='demo-5', base=1, tasks=[task], changes=[])
        second = self.write()
        self.assertNotIn(b'id="prompt-A001"', second)
        self.assertIn(b'id="prompt-A002"', second)
        self.assertIn(b'id="T001"', second)

    def test_conflicts(self):
        first = self.write()
        self.patch.update(cursor='other')
        self.assertEqual(first, self.write(False))
        self.patch.update(base=1, thread='other')
        self.assertEqual(first, self.write(False))

    def test_escaping(self):
        self.patch['tasks'][0]['action'] = '</script><script>alert(42)</script>'
        self.assertNotIn(b'<script>alert(42)', self.write())
