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
        env = patch.dict(os.environ, HOME=tmp.name, ZDOTDIR=tmp.name, PATH=tmp.name, REX_METER_HIDE='',
                         CODEX_HOME='', CLAUDE_CONFIG_DIR='', XDG_DATA_HOME='')
        env.start()
        self.addCleanup(env.stop)
        self.api = runpy.run_path(str(root/'rex-meter'))

    def cli(self, *args, data='', check=True):
        return subprocess.run([sys.executable, root/'rex-meter', *args], input=data,
                              capture_output=True, text=True, check=check)

    def test_forecast(self):
        predict = self.api['forecast']
        now = 100000
        points = [[now-600,60,now+3600],[now-300,65,now+3600],[now,70,now+3600]]
        self.assertEqual(predict(points,now),('Est. runout',now+1800))
        self.assertEqual(predict(points,now+601),('Awaiting update',None))
        self.assertEqual(predict(points[:2],now),('Collecting data',None))
        self.assertEqual(predict([[t,p,now+1200] for t,p,e in points],now),('On track',None))
        self.assertEqual(predict(points,now,True),('Collecting data',None))
        weekly = [[now-7200,65,now+90000],[now-3600,68,now+90000],[now,70,now+90000]]
        self.assertEqual(predict(weekly,now,True),('Est. runout',now+43200))
        history = {'5h':points}
        self.api['observe'](history,'5h',now+60,71,now+18000)
        self.assertEqual(len(history['5h']),1)

    def test_claude_redraw_does_not_replace_newer_limits(self):
        import datetime,time
        now = time.time()
        track = self.home/'session.jsonl'
        for age,percent in [(60,82),(900,77),(30,77)]:
            record = {'type':'assistant','timestamp':datetime.datetime.fromtimestamp(now-age).isoformat(),
                      'message':{'usage':{'input_tokens':10}}}
            track.write_text(json.dumps(record)+'\n')
            with patch('builtins.print'):
                self.api['hook']({'transcript_path':str(track),'rate_limits':{
                    'seven_day':{'used_percentage':percent,'resets_at':int(now+7200)}}})
        saved = json.loads(self.api['cache'].read_text())
        self.assertEqual(saved['7d'][0],82)
        self.assertAlmostEqual(saved['time'],now-60,places=4)
        update = self.api['update_claude']
        self.assertEqual(update({'time':now,'5h':[20,now+900]})['7d'][0],82)
        self.assertEqual(update({'time':now,'7d':[2,now+604800]})['7d'][0],2)

    def test_claude_status_rows(self):
        import time
        now = time.time()
        for seconds,pct in [(600,60),(300,65),(0,70)]:
            with patch('time.time',return_value=now-seconds), patch('builtins.print'):
                self.api['hook']({'rate_limits':{
                    'five_hour':{'used_percentage':pct,'resets_at':int(now+1200)},
                    'seven_day':{'used_percentage':81,'resets_at':int(now+90000)}}})
        out = self.api['view'](self.api['Reader'](),36,36,False)
        self.assertIn('On track',out)
        self.assertIn('Collecting data',out)
        self.assertNotIn('Est. runout',out)

    def test_claude_projection_survives_restart(self):
        import time
        now = time.time()
        for seconds,pct in [(600,60),(300,65),(0,70)]:
            with patch('time.time',return_value=now-seconds), patch('builtins.print'):
                self.api['hook']({'rate_limits':{'five_hour':{
                    'used_percentage':pct,'resets_at':int(now+3600)}}})
        out = self.api['view'](self.api['Reader'](),36,36,False)
        self.assertIn('Est. runout',out)
        self.assertIn('Before reset',out)

    def test_codex_duration_mapping(self):
        windows = self.api['codex_windows']
        weekly = dict(window_minutes=10080,used_percent=42)
        short = dict(window_minutes=300,used_percent=7)
        legacy = dict(used_percent=33)
        self.assertEqual(list(windows(dict(primary=weekly,secondary=short))),
                         [('5h',short),('7d',weekly)])
        self.assertEqual(list(windows(dict(secondary=weekly))),[('7d',weekly)])
        self.assertEqual(list(windows(dict(primary=weekly,secondary=legacy))),[('7d',weekly)])
        self.assertEqual(list(windows(dict(primary=legacy))),[('5h',legacy)])
        self.assertEqual(list(windows(dict(primary=dict(legacy,window_minutes=1440))))[0][0],'1d')

    def test_codex_weekly_primary_forecast(self):
        import time,datetime
        folder = self.api['codex_root']
        folder.mkdir(parents=True)
        now = time.time()
        reader = self.api['Reader']()
        reader.update()
        reader.start = now-86400
        path = folder/'weekly.jsonl'
        def sample(minutes,pct):
            stamp = datetime.datetime.fromtimestamp(now-minutes*60).isoformat()
            window = dict(window_minutes=10080,used_percent=pct,resets_at=int(now+86400))
            return json.dumps(dict(timestamp=stamp,payload=dict(type='token_count',
                rate_limits=dict(primary=window,secondary=None))))+'\n'
        path.write_text(sample(10,60)+sample(5,65)+sample(0,70))
        out = self.api['view'](reader,42,40,False)
        self.assertNotIn('5h',out)
        self.assertIn('7d',out)
        self.assertIn('30%',out)
        self.assertIn('Collecting data',out)
        self.assertNotIn('Est. runout',out)
        with path.open('a') as fp:
            fp.write(sample(90,50))
        out = self.api['view'](reader,42,40,False)
        self.assertIn('Est. runout',out)
        self.assertNotIn(('CODEX','5h'),reader.history)

    def test_codex_out_of_order(self):
        import time,datetime
        folder = self.api['codex_root']
        folder.mkdir(parents=True)
        now = time.time()
        records = []
        for mins,pct in [(0,70),(10,60),(5,65)]:
            stamp = datetime.datetime.fromtimestamp(now-60*mins).isoformat()
            window = {'used_percent':pct,'resets_at':int(now+3600)}
            records.append(json.dumps({'timestamp':stamp,'payload':{'type':'token_count','rate_limits':{'primary':window}}}))
        (folder/'sample.jsonl').write_text('\n'.join(records)+'\n')
        reader = self.api['Reader']()
        reader.day = datetime.date.today()
        reader.start = now-7200
        reader.positions, reader.events, reader.codex = {},[{},{}],{}
        out = self.api['view'](reader,36,36,False)
        self.assertIn('Est. runout',out)
        self.assertIn('Before reset',out)
        self.assertRegex(out,r'ctx.*\n +\n Today')

    def test_large_theme_library(self):
        store = self.api['store_palette']
        for i in range(40):
            store(f'saved-{i:02}',{'title':f'#{i:06x}'})
        with self.assertRaises(FileExistsError):
            store('saved-00',{})
        with self.assertRaises(ValueError):
            store('../escape',{})
        (self.api['library']/'broken.json').write_text('{')
        menu = self.api['picker']()
        self.assertEqual(len(menu[0]),45)
        menu = self.api['choose'](menu,b'k')
        for height in (9,14,30):
            frame = self.api['view'](self.api['Reader'](),36,height,menu=menu)
            self.assertIn('› 45  saved-39',frame)
            self.assertIn('Enter save',frame)
            self.assertLessEqual(len(frame.splitlines()),height)
        self.api['choose'](menu,b'\r')
        self.assertEqual(self.api['picker']()[1],44)
        self.cli('theme','save','my-mix')
        self.cli('theme','default')
        self.cli('theme','my-mix')
        self.assertEqual(self.api['current_theme'](),{'title':'#000027'})

    def test_theme_picker(self):
        choose = self.api['choose']
        menu = choose(self.api['picker'](),b'2')
        preview = self.api['view'](self.api['Reader'](),36,20,menu=menu)
        self.assertIn('› 2  cyn-pink',preview)
        self.assertIn('▃▃▁▁',preview)
        self.assertIn('\033[48;2;0;0;0m',preview)
        self.assertIsNone(choose(menu,b'\x1b'))
        self.assertEqual(self.api['current_theme'](),{})
        self.assertIsNone(choose(menu,b'\r'))
        self.assertEqual(self.api['picker']()[1],1)
        self.assertEqual(choose(menu,b'k')[1],0)

    def test_theme_roundtrip_and_refresh(self):
        self.cli('report','Demo',data=sample)
        reader = self.api['Reader']()
        def draw(): return self.api['view'](reader,36,36)
        self.assertIn('t default',draw())
        self.cli('theme','ocean')
        self.assertIn('t ocean',draw())
        self.cli('theme','set','background','#000000')
        self.assertEqual(draw().count('\033[48;2;0;0;0m'),36)
        self.cli('theme','set','normal','#0102FF')
        self.assertIn('\033[38;2;1;2;255m',draw())
        path = self.home/'shared.json'
        self.cli('theme','export',path)
        self.assertNotEqual(self.cli('theme','export',path,check=False).returncode,0)
        self.cli('theme','default')
        self.assertNotIn('\033[38;2;',draw())
        self.cli('theme','import',path)
        self.assertIn('\033[38;2;1;2;255m',draw())
        self.assertNotIn('\033',self.cli('once').stdout)

    def test_theme_validation_and_clipboard(self):
        self.api['save_theme']({'title':'#ABCDEF'})
        cmd = self.api['theme_command']
        with patch('subprocess.run') as copy:
            cmd(['copy'])
            raw = copy.call_args.kwargs['input']
        self.api['save_theme']({})
        with patch('subprocess.check_output',return_value=raw.encode()):
            cmd(['paste'])
        for bad in ({'title':'\033[2J'},{'run':'#123456'},['invalid']):
            path = self.home/'theme.json'
            path.write_text(json.dumps(bad))
            self.assertNotEqual(self.cli('theme','import',path,check=False).returncode,0)
            self.assertEqual(self.api['current_theme'](),{'title':'#ABCDEF'})

    def test_path_detection_and_setup(self):
        self.assertIn('No agents detected',self.cli('once').stdout)
        for key in ('codex','claude','opencode','gemini'):
            path = self.home/key
            path.touch(mode=0o700)
        self.assertEqual(set(self.api['sources']),self.api['detect']())
        subprocess.run([sys.executable,root/'install.py'],check=True,capture_output=True)
        config = self.home/'.claude/settings.json'
        self.assertIn('rex-meter hook',json.loads(config.read_text())['statusLine']['command'])

    def test_auto_readers(self):
        import datetime
        import sqlite3
        import time
        db = self.api['opencode_db']
        db.parent.mkdir(parents=True)
        conn = sqlite3.connect(db)
        conn.execute('create table message(time_created integer,data text)')
        msg = {'role':'assistant','tokens':{'input':100,'output':52,'cache':{'read':34,'write':5}}}
        conn.executemany('insert into message values (?,?)',[(int(time.time()*1000),json.dumps(msg)),(0,json.dumps(msg))])
        conn.commit()
        conn.close()
        reader = self.api['Reader']()
        def read(): return self.api['view'](reader,36,36,False)
        self.assertIn('139',read())
        self.assertNotIn('GEMINI',read())
        folder = self.api['gemini_root']/'project/chats'
        folder.mkdir(parents=True)
        m = {'type':'gemini','id':'one','tokens':{'input':568,'output':40,'thoughts':9},
             'timestamp':datetime.datetime.now().isoformat()}
        (folder/'session-test.jsonl').write_text(json.dumps(m)+'\n'+json.dumps(m)+'\n')
        (folder/'session-old.json').write_text(json.dumps({'messages':[m]}))
        self.assertIn('GEMINI',read())
        self.assertIn('568',read())
        self.assertIn('49',read())
        self.cli('report','Gemini',data=sample)
        self.assertNotIn('GEMINI',read())
        self.assertIn('58%',read())

    def test_refresh_and_removal(self):
        reader = self.api['Reader']()
        def read():
            return self.api['view'](reader, 32, 20, False)
        self.api['codex_root'].mkdir(parents=True)
        self.assertIn('CODEX', read())
        self.cli('report','My Agent',data=sample)
        self.assertIn('58%', read())
        self.cli('report','My Agent',data='{"context":99}')
        self.assertNotIn('Monthly', read())
        self.assertIn('1%', read())
        self.cli('forget','My Agent')
        self.assertNotIn('My Agent', read())

    def test_validation_and_isolation(self):
        self.cli('report','Good',data=sample)
        for name,data in [('../outside',sample),('Claude',sample),('Good','{"context":101}'),
                          ('Bad','{"today":{"input":-1}}'),('Bad','{"context":NaN}')]:
            self.assertNotEqual(self.cli('report',name,data=data,check=False).returncode,0)
        (self.api['agents']/'Broken.json').write_text('{')
        self.api['claude_root'].mkdir(parents=True)
        out = self.cli('once').stdout
        for text in ('CLAUDE','Good','58%','Invalid JSON data'):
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

    def test_sidebar_width(self):
        blocks = [{'block_id':'left','window_id':'tab'}]
        tab = {'window_id':'tab','focused_block_id':'left','layers':[]}
        view = {'session_id':'session','active_window_id':'tab','windows':[tab]}
        def read(cmd):
            return json.dumps({'blocks':blocks} if cmd[1]=='block' else view)
        with patch.dict(os.environ,REX_BLOCK='left'), patch('subprocess.check_output',side_effect=read), patch('subprocess.call') as call:
            self.api['launch']([])
            args = call.call_args.args[0]
            self.assertEqual(args[args.index('--ratio')+1],'25')
            blocks.append({'block_id':'right','window_id':'tab','label':'Usage'})
            tab['layers'] = [{'layout':{'split':{'direction':'horizontal',
                'before':{'block_id':'left'},'after':{'block_id':'right'}}}}]
            self.api['launch'](['--width','30'])
            self.assertEqual(json.loads(call.call_args.args[0][-1])['ratio'],0.7)

    def test_reuse_right_shell(self):
        split = dict(direction='horizontal',ratio=0.5,before={'block_id':'left'},after={'block_id':'right'})
        tab = dict(window_id='tab',layers=[{'layout':{'split':split}}])
        view = dict(session_id='session',windows=[tab])
        blocks = [dict(block_id=k,window_id='tab',label='shell') for k in ('left','right')]
        launch = self.api['launch']
        with patch.dict(os.environ,REX_BLOCK='right'), patch('subprocess.check_output',
                side_effect=[json.dumps({'blocks':blocks}),json.dumps(view)]), patch(
                'subprocess.call',return_value=0) as call, patch.dict(launch.__globals__,live=lambda:None):
            self.assertEqual(launch([]),0)
            cmds = [c.args[0] for c in call.call_args_list]
            self.assertFalse(any('split' in cmd for cmd in cmds))
            self.assertEqual([json.loads(cmd[-1])['ratio'] for cmd in cmds if 'api' in cmd],[0.75,0.5])
            self.assertEqual([cmd[-1] for cmd in cmds if 'rename' in cmd],['Usage','shell'])

        replies = [json.dumps({'blocks':blocks}),json.dumps(view),json.dumps({'blocks':blocks})]
        with patch.dict(os.environ,REX_BLOCK='right'), patch('subprocess.check_output',
                side_effect=replies), patch('subprocess.call',return_value=0) as call, patch.dict(
                launch.__globals__,live=lambda:True):
            self.assertEqual(launch([]),0)
            self.assertEqual(call.call_args.args[0][-3:],['block','close','right'])

    def test_usage_toggle_persists(self):
        self.cli('report','Demo',data=json.dumps({'limits':{'Daily':{'used':80}},'context':35}))
        self.assertEqual(self.api['usage_mode'](),'remaining')
        reader = self.api['Reader']()
        before = self.api['view'](reader,44,30)
        self.assertIn('20%',before)
        self.assertIn('65%',before)
        self.api['toggle_usage']()
        after = self.api['view'](reader,44,30)
        self.assertIn('80%',after)
        self.assertIn('35%',after)
        self.assertEqual(before.count('\033[38;5;220m'),after.count('\033[38;5;220m'))
        self.assertIn('REX  /  USED',self.cli('once').stdout)
        self.assertIn('Claude · used',self.cli('hook',data='{"context_window":{"used_percentage":35}}').stdout)
        self.api['toggle_usage']()
        self.assertIn('REMAINING',self.cli('once').stdout)

    def test_invalid_mode_defaults_to_remaining(self):
        path = self.api['mode_path']
        path.parent.mkdir(parents=True)
        path.write_bytes(b'bad mode')
        self.assertEqual(self.api['usage_mode'](),'remaining')

    def test_remaining_gauges(self):
        self.cli('report','Demo',data=json.dumps({'limits':{'Full':{'used':0},'Empty':{'used':100}},'context':73}))
        out = self.cli('once').stdout
        self.assertIn('REMAINING',out)
        self.assertRegex(out,r'Full +▃+ +100%')
        self.assertRegex(out,r'Empty +▁+ +0%')
        self.assertRegex(out,r'ctx +▃+▁+ +27%')

    def test_opt_in_startup(self):
        def run(script,*args):
            return subprocess.run([sys.executable,root/script,*args],check=True,
                                  capture_output=True,text=True).stdout
        rc = self.home/'.zshrc'
        helper = self.home/'.local/bin/rex-meter-start'
        rc.write_bytes(b'# my settings')
        run('install.py')
        self.assertFalse(helper.exists())
        self.assertIn('Disabled',run('autostart.py','status'))
        for _ in range(2):
            run('autostart.py','enable')
        self.assertIn('Enabled',run('autostart.py','status'))
        self.assertEqual(rc.read_bytes().count(b'# End Meters for Rex'),1)
        self.assertEqual((self.home/'.zshrc.before-rex-meter').read_bytes(),b'# my settings')
        with rc.open('ab') as f:
            f.write(b'\n# later changes\n')
        run('autostart.py','disable')
        self.assertEqual(rc.read_bytes(),b'# my settings\n# later changes\n')
        self.assertFalse(helper.exists())
        run('autostart.py','enable')
        run('install.py','remove')
        self.assertFalse(helper.exists())
        self.assertNotIn('rex-meter',rc.read_text())

    def test_startup_one_meter_per_tab(self):
        meter = self.home/'.local/bin/rex-meter'
        meter.parent.mkdir(parents=True)
        meter.touch()
        rows = [{'block_id':'a','window_id':'one'},{'block_id':'b','window_id':'two'}]
        with patch.dict(os.environ,REX_BLOCK='a'), patch('time.sleep'), \
             patch('subprocess.check_output') as read, patch('subprocess.run') as split:
            read.return_value = json.dumps({'blocks':rows})
            runpy.run_path(str(root/'rex-meter-start'))
            args = split.call_args.args[0]
            self.assertIn('--focus=false',args)
            self.assertEqual(args[args.index('--ratio')+1],'25')
            rows.append({'block_id':'c','window_id':'one'})
            read.return_value = json.dumps({'blocks':rows})
            runpy.run_path(str(root/'rex-meter-start'))
            split.assert_called_once()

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
