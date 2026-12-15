import subprocess,hashlib,json,os,shlex,shutil,sys,tempfile
from pathlib import Path
target=Path.home()/'.local/bin/rex-meter'
src=Path(__file__).with_name('rex-meter')
config=Path(os.getenv('CLAUDE_CONFIG_DIR') or Path.home()/'.claude')/'settings.json'
original=config.read_bytes() if config.exists() else b'{}'
settings=json.loads(original)
hook={'type':'command','command':shlex.quote(str(target))+' hook'}
remove=sys.argv[1:]==['remove']
if target.exists() and target.read_bytes()!=src.read_bytes():
    if remove or hashlib.sha256(target.read_bytes()).hexdigest() not in ('4c26718471dd231b823c932411514cee81ddb54094ba9638d8dee0eaefa4c271','ea87d2b69308fa30f8aac714a6a177d481864bfd9235be165adf628c3b6cdeec','097ca964c626029ba5d0a683a4b8c4ed6450ab7dc1c47d49b640814e2a3139e3','0fda96b910e5f838ae59cf92f923bedea778e3355e26dc0d6af74b6d515b6875','d530c3f320efc4994141e9dde954684f5cf4d7b7ec862b87215763bc4b1aa2e4','e5875c2cf1636e85c61c702825724848d1bb979ab6fc3588046ae2c4ec162aee','382a7ced0a53ce37a83ceccb6e443c82b6f63f60c7b0203488a4e4ca868bd1ae','a80bda75958d4b246b9da9e4d2cae69c3e954ff1cc76efd96154f058b97c2f50','fcb4e5d364c585fc36122c07dc2699c5eb642782e43d35e6adcf40a73c71035b','f0b1566afc72806202fb51eaee904f263026e72cbc7f18766eb9135b376040b4','b3d73617df1fede64b9276a8e287ac68dc26aa4c701147b33bf6a35db55184c3','7723bb89b9c1f3741c43028371ed7b70b84213b6382a9760e8fa4cc5cb128e4e','677bafbce49b2809a1055b904ebe0a686df4bce051fb7426f28813af3bb38320','bd7949aac8f5fb83354971afad6fb40cdc54bb646ed412cb229ea0a3d51b5fca','3cb12540e14ef9feb3d7d29863f4ba3b790341841082d905263bf37cdee9ca4a'):
        sys.exit('Different rex-meter already installed')
if remove:
    if settings.get('statusLine')==hook: del settings['statusLine']
else:

    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(src,target)
    target.chmod(0o700)
    if (config.exists() or shutil.which('claude')) and '--no-hook' not in sys.argv:
        settings.setdefault('statusLine',hook)
    if settings.get('statusLine')!=hook:
        print('Skipping Claude status line')
if settings!=json.loads(original):
    backup=config.with_name('settings.json.before-rex-meter')
    config.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    if config.exists() and not backup.exists():
        with backup.open('xb') as f:
            os.fchmod(f.fileno(),0o600)
            f.write(original)
    with tempfile.NamedTemporaryFile('w',dir=config.parent,delete=False) as f:
        json.dump(settings,f,indent=2,ensure_ascii=False)
        f.write('\n')
    if (config.read_bytes() if config.exists() else b'{}')!=original: sys.exit('Settings changed during install')
    os.replace(f.name,config)
if remove:
    from autostart import configure
    configure("disable")
    target.unlink(missing_ok=True)
print('Removed' if remove else 'Installed',target)

if not remove: subprocess.run([sys.executable,target,'detect'],check=True)
