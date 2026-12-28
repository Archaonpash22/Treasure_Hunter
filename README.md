# Treasure Hunter

Karten-App für Windows mit LiDAR-Geländebildern für ganz Europa, Fundstellen und eingetragenen Bodendenkmälern.

## Installieren

`TreasureHunter-Setup-….exe` vom [neuesten Release](https://github.com/Archaonpash22/Treasure_Hunter/releases/latest)
laden und starten. Alles Nötige (Python, Qt, Browser-Teil) ist dabei; Administratorrechte sind nicht nötig.
Windows 11 oder Windows 10 ab Version 1809, 64 Bit.

Das Setup ist nicht mit einem Windows-Zertifikat signiert. Meldet sich SmartScreen: „Weitere Informationen“ › „Trotzdem ausführen“.

Marker, Karten-Cache und geladene Updates liegen unter `%LOCALAPPDATA%\TreasureHunter` und bleiben bei Updates und
beim Deinstallieren erhalten.

## Updates

Die App sucht beim Start im Hintergrund nach einem neueren stabilen Release, lädt es und installiert es beim Beenden,
oder sofort über den Knopf oben. Installiert wird nur, was mit dem Schlüssel des Herausgebers signiert ist (Ed25519).
Abschalten: Menü „…“ › „Updates automatisch installieren“.

## Aus dem Quellcode

`start.bat` richtet alles ein und startet die App. Tests: `python -m unittest discover -s tests`

Setup bauen (Windows, Python 3.13, [Inno Setup 7](https://jrsoftware.org/isinfo.php)):

    pip install -r requirements.txt pyinstaller
    python installer/build_release.py <Ausgabeordner> <Pfad zu ISCC.exe>

Dafür ist ein eigener Signaturschlüssel nötig (`python installer/sign.py`, öffentlicher Teil in `updater.py`).
