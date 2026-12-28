"""Where the app keeps what it writes (markers, caches, map.html).

Started from the project folder that is the project folder itself. The installed app keeps it in the user's
local app data: its program folder is replaced by updates and removed by the uninstaller.
"""
import os
import sys

FROZEN = bool(getattr(sys, 'frozen', False))


def _data_dir():
    own = os.environ.get('TREASURE_HUNTER_DATA')  # test runs
    if own:
        return os.path.abspath(own)
    if FROZEN:
        return os.path.join(os.environ.get('LOCALAPPDATA') or os.path.expanduser('~'), 'TreasureHunter')
    return os.path.dirname(os.path.abspath(__file__))


DATA_DIR = _data_dir()
os.makedirs(DATA_DIR, exist_ok=True)
