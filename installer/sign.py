"""Signing key for updates. It lives only on the publisher's PC, outside the project, and is never printed.

python installer/sign.py    creates the key if there is none and prints the public key for updater.py
"""
import base64
import os
import subprocess

from cryptography.hazmat.primitives import serialization as ser
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

KEY = os.environ.get('TREASURE_HUNTER_SIGNING_KEY') or os.path.join(
    os.path.expanduser('~'), '.treasure_hunter_signing', 'update_key.pem')


def private_key():
    with open(KEY, 'rb') as f:
        return ser.load_pem_private_key(f.read(), None)


def public_key():
    raw = private_key().public_key().public_bytes(ser.Encoding.Raw, ser.PublicFormat.Raw)
    return base64.b64encode(raw).decode()


def sign(data):
    return base64.b64encode(private_key().sign(data)) + b'\n'


if __name__ == '__main__':
    if not os.path.exists(KEY):
        folder = os.path.dirname(KEY)
        os.makedirs(folder, exist_ok=True)
        # only this Windows account may read the folder
        subprocess.run(['icacls', folder, '/inheritance:r', '/grant:r', f"{os.environ['USERNAME']}:(OI)(CI)F"],
                       check=True, stdout=subprocess.DEVNULL)
        with open(KEY, 'xb') as f:
            f.write(Ed25519PrivateKey.generate().private_bytes(
                ser.Encoding.PEM, ser.PrivateFormat.PKCS8, ser.NoEncryption()))
    print(public_key())
