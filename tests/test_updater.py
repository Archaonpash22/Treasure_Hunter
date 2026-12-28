import base64, functools, hashlib, http.server, json, os, sys, tempfile, threading, unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
import updater

KEY = Ed25519PrivateKey.generate()
KEYS = (base64.b64encode(KEY.public_key().public_bytes_raw()).decode(),)
SETUP = b'setup' * 1000


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


class UpdaterTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.www = os.path.join(self.tmp.name, 'www')
        os.mkdir(self.www)
        self.server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=self.www))
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.url = f'http://127.0.0.1:{self.server.server_port}/'

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.tmp.cleanup()

    def put(self, name, data):
        with open(os.path.join(self.www, name), 'wb') as f:
            f.write(data)

    def release(self, version='1.2.0', key=KEY, setup=SETUP, tag=None, **extra):
        name = f'TreasureHunter-Setup-{version}.exe'
        m = json.dumps({'app': 'TreasureHunter', 'version': version, 'file': name, 'size': len(SETUP),
                        'sha256': hashlib.sha256(SETUP).hexdigest()}).encode()
        self.put(name, setup)
        self.put('update.json', m)
        self.put('update.json.sig', base64.b64encode(key.sign(m)))
        self.put('latest', json.dumps({'tag_name': tag or 'v' + version, 'draft': False, 'prerelease': False, 'assets': [
            {'name': n, 'browser_download_url': self.url + n} for n in (name, 'update.json', 'update.json.sig')], **extra}).encode())

    def updater(self, current='1.1.0'):
        return updater.Updater(os.path.join(self.tmp.name, 'updates'), self.url + 'latest', current, KEYS)

    def test_newer_release_is_loaded_and_checked(self):
        self.release()
        u = self.updater()
        path = u.download(u.find())
        with open(path, 'rb') as f:
            self.assertEqual(f.read(), SETUP)
        self.updater('1.2.0').clean()  # after the installation
        self.assertFalse(os.path.exists(path))

    def test_no_release_same_older_or_prerelease(self):
        self.assertIsNone(self.updater().find())  # 404
        for v in ('1.1.0', '1.0.9'):
            self.release(v)
            self.assertIsNone(self.updater().find())
        self.release('1.10.0')
        self.assertIsNotNone(self.updater('1.9.0').find())  # compared as numbers
        self.release(prerelease=True)
        self.assertIsNone(self.updater().find())

    def test_foreign_key_and_changed_description_are_refused(self):
        self.release(key=Ed25519PrivateKey.generate())
        self.assertRaises(updater.UpdateError, self.updater().find)
        self.release()
        with open(os.path.join(self.www, 'update.json'), 'ab') as f:
            f.write(b' ')
        self.assertRaises(updater.UpdateError, self.updater().find)

    def test_old_signed_setup_under_a_new_tag_is_refused(self):
        self.release('1.0.0', tag='v9.0.0')
        self.assertRaises(updater.UpdateError, self.updater().find)

    def test_changed_setup_is_refused_and_removed(self):
        for bad in (b'x' + SETUP[1:], SETUP + b'x', SETUP[:-1]):
            self.release(setup=bad)
            u = self.updater()
            self.assertRaises(updater.UpdateError, u.download, u.find())
            self.assertEqual(os.listdir(u.folder), [])

    def test_the_shipped_key_is_a_key(self):
        for k in updater.PUBLIC_KEYS:
            self.assertEqual(len(base64.b64decode(k)), 32)


if __name__ == '__main__':
    unittest.main()
