"""Manage the optional Rex-only zsh startup block."""
import argparse
import os
from pathlib import Path
import tempfile

root = Path(__file__).resolve().parent
helper = Path.home()/'.local/bin/rex-meter-start'
rc = Path(os.getenv('ZDOTDIR') or Path.home())/'.zshrc'
snippet = (root/'startup.zsh').read_bytes()
source = (root/'rex-meter-start').read_bytes()


def configure(action):
    path = rc.resolve()
    original = path.read_bytes() if path.exists() else b''
    installed = snippet in original
    matches = helper.is_file() and helper.read_bytes() == source
    if action == 'status':
        print('Enabled' if installed and matches and os.access(helper,os.X_OK)
              else 'Incomplete' if installed else 'Disabled', rc)
        return
    if action == 'enable':
        if not helper.with_name('rex-meter').is_file():
            raise SystemExit('Install rex-meter first with /usr/bin/python3 install.py')
        if not installed and (b'# End Meters for Rex' in original or b'rex-meter-start' in original):
            raise SystemExit(f'Existing custom startup entry preserved in {rc}')
        if helper.is_symlink() or (helper.exists() and not matches):
            raise SystemExit(f'Existing helper preserved at {helper}')
        if not matches:
            with helper.open('xb') as stream:
                stream.write(source)
        helper.chmod(0o700)
        updated = original if installed else original+snippet
    else:
        if not installed:
            return
        updated = original.replace(snippet,b'',1)

    if updated != original:
        path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        backup = rc.with_name('.zshrc.before-rex-meter')
        if action == 'enable' and path.exists() and not backup.exists():
            with backup.open('xb') as stream:
                os.fchmod(stream.fileno(),0o600)
                stream.write(original)
        with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as stream:
            stream.write(updated)
            if path.exists():
                os.fchmod(stream.fileno(),path.stat().st_mode & 0o777)
        temp = Path(stream.name)
        try:
            if (path.read_bytes() if path.exists() else b'') != original:
                raise SystemExit(f'{rc} changed during setup, please retry')
            os.replace(temp,path)
        finally:
            temp.unlink(missing_ok=True)
    if action == 'disable' and matches and not helper.is_symlink():
        helper.unlink()
    print('Enabled' if action == 'enable' else 'Disabled',rc)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['enable','disable','status'])
    configure(parser.parse_args().action)
