import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

root = Path(__file__).resolve().parent
sample = (root/'examples/usage.json').read_text()


class MeterTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        env = patch.dict(os.environ, HOME=tmp.name, REX_METER_HIDE='')
        env.start()
        self.addCleanup(env.stop)
        self.api = runpy.run_path(str(root/'rex-meter'))

    def cli(self, *args, data='', check=True):
        return subprocess.run([sys.executable, root/'rex-meter', *args], input=data,
                              capture_output=True, text=True, check=check)

    def test_refresh_and_removal(self):
        reader = self.api['Reader']()
        def read():
            return self.api['view'](reader, 32, 20, False)
        self.assertIn('CODEX', read())
        self.cli('report','My Agent',data=sample)
        self.assertIn('42%', read())
        self.cli('report','My Agent',data='{"context":99}')
        self.assertNotIn('Monthly', read())
        self.assertIn('99%', read())
        self.cli('forget','My Agent')
        self.assertNotIn('My Agent', read())

    def test_validation_and_isolation(self):
        self.cli('report','Good',data=sample)
        for name,data in [('../outside',sample),('Claude',sample),('Good','{"context":101}'),
                          ('Bad','{"today":{"input":-1}}'),('Bad','{"context":NaN}')]:
            self.assertNotEqual(self.cli('report',name,data=data,check=False).returncode,0)
        (self.api['agents']/'Broken.json').write_text('{')
        out = self.cli('once').stdout
        for text in ('CLAUDE','Good','42%','Invalid JSON data'):
            self.assertIn(text,out)

    def test_scroll_and_hidden(self):
        os.environ['REX_METER_HIDE']='codex,claude'
        for name in ('Alpha','Bravo','Charlie'):
            self.cli('report',name,data=sample)
        reader = self.api['Reader']()
        first = self.api['view'](reader,32,12)
        self.assertEqual(len(first.splitlines()),12)
        self.assertIn('j/k scroll',first)
        self.assertNotIn('CODEX',first)
        reader.offset=100
        self.assertIn('Charlie',self.api['view'](reader,32,12))

    def test_install_without_claude_or_with_custom_hook(self):
        config = self.home/'.claude/settings.json'
        for existing in (False,True):
            if existing:
                config.parent.mkdir()
                config.write_text('{"statusLine":{"command":"custom"}}')
            subprocess.run([sys.executable,root/'install.py'],check=True,capture_output=True)
            self.assertTrue((self.home/'.local/bin/rex-meter').exists())
            self.assertEqual(config.exists(),existing)
            if existing:
                self.assertEqual(json.loads(config.read_text())['statusLine']['command'],'custom')


if __name__ == '__main__':
    unittest.main()
