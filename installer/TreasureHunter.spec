# PyInstaller recipe. Only the files listed here are shipped: no markers, no caches, no map.html.
import importlib.metadata as md
import os
import re

ROOT = os.path.dirname(SPECPATH)


def files(folder, *endings):
    out = []
    for base, _, names in os.walk(os.path.join(ROOT, folder)):
        for n in names:
            if n.endswith(endings):
                out.append((os.path.join(base, n), os.path.relpath(base, ROOT)))
    return out


datas = (files('assets/countries', '.json') + files('assets/js', '.js') + files('assets/vectors', '.svg')
         + files('poi_data/sites', '.json'))

# licence texts of the bundled libraries
for name in ('PyQt6', 'PyQt6-Qt6', 'PyQt6-WebEngine', 'PyQt6-WebEngine-Qt6', 'PyQt6_sip', 'geopy', 'geographiclib',
             'requests', 'urllib3', 'certifi', 'idna', 'charset-normalizer', 'numpy', 'pillow', 'psutil', 'segno',
             'cryptography', 'pyinstaller'):
    for f in md.distribution(name).files or []:
        if re.search(r'dist-info/.*(LICEN[SC]E|COPYING|NOTICE)', str(f), re.I):
            datas.append((str(f.locate()), os.path.join('licenses', name)))

with open(os.path.join(ROOT, 'version.py'), encoding='utf-8') as f:
    VERSION = re.search(r"VERSION = '([\d.]+)'", f.read())[1]
info = os.path.join(workpath, 'version.txt')
with open(os.path.join(SPECPATH, 'version.txt'), encoding='utf-8') as f:
    text = f.read().replace('1, 0, 0, 0', VERSION.replace('.', ', ') + ', 0').replace('1.0.0', VERSION)
os.makedirs(workpath, exist_ok=True)
with open(info, 'w', encoding='utf-8') as f:
    f.write(text)

a = Analysis([os.path.join(ROOT, 'main.py')], pathex=[ROOT], datas=datas,
             excludes=['tkinter', 'unittest', 'pytest', 'matplotlib', 'IPython'])
# debug copies of the browser resources are not needed
a.datas = [d for d in a.datas if '.debug.' not in d[0]]
a.binaries = [b for b in a.binaries if '.debug.' not in b[0]]
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, exclude_binaries=True, name='TreasureHunter', console=False, upx=False,
          icon=os.path.join(SPECPATH, 'app.ico'), version=info)
coll = COLLECT(exe, a.binaries, a.datas, name='TreasureHunter', upx=False)
