"""Builds the setup and its signed update description from the current commit. Uploads nothing.

python installer/build_release.py <output folder> <path of ISCC.exe>     (see README)
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [HERE, ROOT]
import sign
import updater
from version import VERSION


def main(out, iscc):
    out = os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    assert sign.public_key() in updater.PUBLIC_KEYS, 'the app does not know this signing key'
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        subprocess.run([sys.executable, '-m', 'PyInstaller', '--noconfirm', '--log-level=WARN', f'--distpath={tmp}/dist',
                        f'--workpath={tmp}/work', os.path.join(HERE, 'TreasureHunter.spec')], check=True)
        subprocess.run([iscc, '/Q', f'/DAppVersion={VERSION}', f'/DAppFiles={os.path.abspath(tmp)}\\dist\\TreasureHunter',
                        f'/O{out}', os.path.join(HERE, 'TreasureHunter.iss')], check=True)
    name = f'TreasureHunter-Setup-{VERSION}.exe'
    path = os.path.join(out, name)
    with open(path, 'rb') as f:
        digest = hashlib.file_digest(f, 'sha256').hexdigest()
    data = json.dumps({'app': 'TreasureHunter', 'version': VERSION, 'file': name,
                       'size': os.path.getsize(path), 'sha256': digest}, indent=1).encode()
    for file, content in ((updater.MANIFEST, data), (updater.SIGNATURE, sign.sign(data))):
        with open(os.path.join(out, file), 'wb') as f:
            f.write(content)
    updater.check_manifest(data, sign.sign(data))
    print(name, digest)


if __name__ == '__main__':
    main(*sys.argv[1:])
