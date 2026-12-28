"""Updates of the installed app from the public GitHub releases.

Each release carries the setup, update.json (version, file, size, sha256) and update.json.sig, an Ed25519
signature of update.json. Only the public key is in the app: a setup is started only if the signature, the
size and the checksum fit and its version is higher than the running one. No Git and no login are needed;
without a network nothing happens.
"""
import base64
import ctypes
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

import requests
from PyQt6.QtCore import QThread, pyqtSignal

import app_paths
from version import VERSION

REPO = 'Archaonpash22/Treasure_Hunter'
# TREASURE_HUNTER_UPDATE_API points test runs elsewhere; the signature is demanded there as well.
API = os.environ.get('TREASURE_HUNTER_UPDATE_API') or f'https://api.github.com/repos/{REPO}/releases/latest'
DOWNLOADS = f'https://github.com/{REPO}/releases/download/'
PUBLIC_KEYS = ('AIfZjWEyDBBMif/9zSkTSsxTIYCFsdLg/VrNuZhin9k=',)  # more than one allows changing the key
MANIFEST, SIGNATURE = 'update.json', 'update.json.sig'
MAX_SETUP = 1024 ** 3
FOLDER = os.path.join(app_paths.DATA_DIR, 'updates')


class UpdateError(Exception):
    pass


def number(version):
    """'v1.2.3' -> (1, 2, 3); anything but a plain stable version is an error."""
    m = re.fullmatch(r'v?(\d{1,5})\.(\d{1,5})\.(\d{1,5})', version or '')
    if not m:
        raise UpdateError(f'unbekannte Versionsangabe {version!r}')
    return tuple(map(int, m.groups()))


def check_manifest(data, signature, keys=None):
    """The signed content of update.json; raises UpdateError if the signature or a field is wrong."""
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    try:
        raw = base64.b64decode(signature.strip(), validate=True)
    except ValueError:
        raise UpdateError('Signatur ist unlesbar')
    for key in keys or PUBLIC_KEYS:
        try:
            Ed25519PublicKey.from_public_bytes(base64.b64decode(key)).verify(raw, data)
            break
        except InvalidSignature:
            continue
    else:
        raise UpdateError('Signatur ist ungültig')
    m = json.loads(data)
    if m.get('app') != 'TreasureHunter' or m.get('file') != f"TreasureHunter-Setup-{m.get('version')}.exe" \
            or not re.fullmatch('[0-9a-f]{64}', str(m.get('sha256'))) \
            or type(m.get('size')) is not int or not 0 < m['size'] <= MAX_SETUP:
        raise UpdateError('Update-Beschreibung ist unvollständig')
    number(m['version'])
    return m


def file_fits(path, manifest):
    try:
        if os.path.getsize(path) != manifest['size']:
            return False
        with open(path, 'rb') as f:
            return hashlib.file_digest(f, 'sha256').hexdigest() == manifest['sha256']
    except OSError:
        return False


class Updater:
    def __init__(self, folder=FOLDER, api=API, current=VERSION, keys=None):
        self.folder, self.api, self.current, self.keys = folder, api, current, keys
        self.session = requests.Session()
        self.session.headers['User-Agent'] = 'TreasureHunter-Updater'

    def _get(self, url, limit=1 << 20):
        with self.session.get(url, timeout=15, stream=True) as r:
            r.raise_for_status()
            data = r.raw.read(limit + 1, decode_content=True)
        if len(data) > limit:
            raise UpdateError('Antwort ist zu groß')
        return data

    def find(self):
        """The signed manifest of a newer stable release (with 'url'), or None."""
        with self.session.get(self.api, timeout=15, headers={'Accept': 'application/vnd.github+json'}) as r:
            if r.status_code == 404:  # no release yet
                return None
            r.raise_for_status()
            release = r.json()
        if release.get('draft') or release.get('prerelease') or number(release.get('tag_name')) <= number(self.current):
            return None
        urls = {a['name']: a['browser_download_url'] for a in release.get('assets', [])}
        if MANIFEST not in urls or SIGNATURE not in urls:
            raise UpdateError('Release ohne signierte Update-Beschreibung')
        if self.api == f'https://api.github.com/repos/{REPO}/releases/latest' \
                and not all(u.startswith(DOWNLOADS) for u in urls.values()):
            raise UpdateError('fremde Download-Adresse')
        data, signature = self._get(urls[MANIFEST]), self._get(urls[SIGNATURE])
        m = check_manifest(data, signature, self.keys)
        if number(m['version']) != number(release['tag_name']) or m['file'] not in urls:
            raise UpdateError('Update-Beschreibung passt nicht zum Release')
        return {**m, 'url': urls[m['file']], 'signed': (data, signature)}

    def download(self, m, stopped=lambda: False):
        """Path of the checked setup; one that is already complete is not loaded again. None if stopped."""
        os.makedirs(self.folder, exist_ok=True)
        path = os.path.join(self.folder, m['file'])
        if not file_fits(path, m):
            part, size = path + '.part', 0
            with self.session.get(m['url'], timeout=30, stream=True) as r, open(part, 'wb') as f:
                r.raise_for_status()
                for chunk in r.iter_content(1 << 18):
                    size += len(chunk)
                    if stopped() or size > m['size']:
                        break
                    f.write(chunk)
            if stopped():
                return None
            if not file_fits(part, m):
                os.remove(part)
                raise UpdateError('Prüfsumme des Downloads stimmt nicht')
            os.replace(part, path)
        return path

    def clean(self):
        """Removes setups of versions that are installed already, and broken downloads."""
        if not os.path.isdir(self.folder):
            return
        for name in os.listdir(self.folder):
            m = re.fullmatch(r'TreasureHunter-Setup-(\d+\.\d+\.\d+)\.exe', name)
            if name.endswith('.part') or m and number(m[1]) <= number(self.current):
                try:
                    os.remove(os.path.join(self.folder, name))
                except OSError:
                    pass


def can_install():
    """Only the app put there by the setup is updated, never the project folder."""
    return app_paths.FROZEN and os.path.exists(os.path.join(os.path.dirname(sys.executable), 'unins000.exe'))


def start_setup(path, manifest, relaunch):
    """Checks the setup once more and starts it; the setup waits until this app has ended."""
    check_manifest(*manifest['signed'])
    if not file_fits(path, manifest):
        raise UpdateError('Setup wurde verändert')
    markers = os.path.join(app_paths.DATA_DIR, 'markers.json')
    if os.path.exists(markers):
        shutil.copy2(markers, os.path.join(app_paths.DATA_DIR, 'markers.backup.json'))
    # The setup and the new app must not inherit this app's PyInstaller state (its folder on the DLL search path).
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith('_PYI')}
    env['PYINSTALLER_RESET_ENVIRONMENT'] = '1'
    ctypes.windll.kernel32.SetDllDirectoryW(None)
    folder = os.path.dirname(path)
    subprocess.Popen([path, '/SILENT', '/SUPPRESSMSGBOXES', '/NORESTART', '/NOCANCEL', '/UPDATE=1',
                      f'/RELAUNCH={int(relaunch)}', f'/DIR={os.path.dirname(sys.executable)}',
                      f"/LOG={os.path.join(folder, 'setup.log')}"], cwd=folder, env=env, close_fds=True)


class UpdateThread(QThread):
    ready = pyqtSignal(dict, str)   # manifest, path of the checked setup
    nothing = pyqtSignal()
    failed = pyqtSignal(str)

    def run(self):
        try:
            u = Updater()
            u.clean()
            m = u.find()
            if not m:
                self.nothing.emit()
                return
            path = u.download(m, self.isInterruptionRequested)
            if path:
                self.ready.emit(m, path)
        except requests.RequestException as e:
            self.failed.emit(f'keine Verbindung ({type(e).__name__})')
        except Exception as e:  # an update problem must never disturb the app
            self.failed.emit(str(e))
