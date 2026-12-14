import json,os,shlex,shutil,sys,tempfile
from pathlib import Path
target=Path.home()/'.local/bin/rex-meter'
src=Path(__file__).with_name('rex-meter')
config=Path.home()/'.claude/settings.json'
original=config.read_bytes()
settings=json.loads(original)
hook={'type':'command','command':shlex.quote(str(target))+' hook'}
remove=sys.argv[1:]==['remove']
if target.exists() and target.read_bytes()!=src.read_bytes():
    sys.exit('Different rex-meter already installed')
if remove:
    if settings.get('statusLine')==hook: del settings['statusLine']
else:
    if 'statusLine' in settings and settings['statusLine']!=hook: sys.exit('Existing Claude status line preserved')
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src,target)
    target.chmod(0o700)
    settings['statusLine']=hook
if settings!=json.loads(original):
    backup=config.with_name('settings.json.before-rex-meter')
    if not backup.exists():
        with backup.open('xb') as f:
            os.fchmod(f.fileno(),0o600)
            f.write(original)
    with tempfile.NamedTemporaryFile('w',dir=config.parent,delete=False) as f:
        json.dump(settings,f,indent=2,ensure_ascii=False)
        f.write('\n')
    if config.read_bytes()!=original: sys.exit('Settings changed during install')
    os.replace(f.name,config)
if remove: target.unlink(missing_ok=True)
print('Removed' if remove else 'Installed',target)
