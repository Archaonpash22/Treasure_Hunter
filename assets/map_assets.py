# This file contains static assets for the map, such as icons and color definitions.

icons = {
    'start': {'iconUrl': 'assets/vectors/start.svg', 'iconSize': [32, 32]},
    'ziel': {'iconUrl': 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9IiNEQzE0M0MiIHN0cm9rZS13aWR0aD0iMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj4KICA8Y2lyY2xlIGN4PSIxMiIgY3k9IjEyIiByPSIxMCI+PC9jaXJjbGU+CiAgPGNpcmNsZSBjeD0iMTIiIGN5PSIxMiIgcj0iNiI+PC9jaXJjbGU+CiAgPGNpcmNsZSBjeD0iMTIiIGN5PSIxMiIgcj0iMiI+PC9jaXJjbGU+Cjwvc3ZnPg==', 'iconSize': [32, 32]},
    'viereckschanze': {'iconUrl': 'assets/vectors/viereckschanze.svg', 'iconSize': [32, 32]},
    'kastell': {'iconUrl': 'assets/vectors/castle.svg', 'iconSize': [32, 32]},
    'siedlung': {'iconUrl': 'assets/vectors/settlement.svg', 'iconSize': [32, 32]},
    'coin': {'iconUrl': 'assets/vectors/coin.svg', 'iconSize': [32, 32]},
    'treasure': {'iconUrl': 'assets/vectors/treasure.svg', 'iconSize': [32, 32]},
    'modern': {'iconUrl': 'assets/vectors/eagle.svg', 'iconSize': [32, 32]},
    'punkt': {'iconUrl': 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9IiM2YzcyYjAiIHN0cm9rZS13aWR0aD0iMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48Y2lyY2xlIGN4PSIxMiIgY3k9IjEyIiByPSI4Ij48L2NpcmNsZT48L3N2Zz4=', 'iconSize': [32, 32]},
    'münze': {'iconUrl': 'assets/vectors/coin.svg', 'iconSize': [32, 32]},
    'burg': {'iconUrl': 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9IiMwMDAwMDAiIHN0cm9rZS13aWR0aD0iMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNMjIgMjB2LTJoLTJ2Mmgyem0tMi00aDJ2LTJoLTJ2MnptLTQtMi4yVjIwaDR2LTQuMkwxMiAxMi44bC04IDQuNXYtNC40bDEwLjYtNi4ybC0yLjYtMS41TDEyIDJsLTcgNHYxMGMwIDIgMCAyIDIgMmgyMGMwIDIgMCAyIDIgMiAyem0tMTAgMGgybTAtNmgwbS00IDhoNGm0LTZoMGm0IDhoNGm0LTZoMCI+PC9wYXRoPjwvc3ZnPg==', 'iconSize': [32, 32]},
    'bunker': {'iconUrl': 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy52My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld0JveD0iMCAwIDI0IDI0IiBmaWxsPSJub25lIiBzdHJva2U9IiMwMDAwMDAiIHN0cm9rZS13aWR0aD0iMiIgc3Ryb2tlLWxpbmVjYXA9InJvdW5kIiBzdHJva2UtbGluZWpvaW49InJvdW5kIj48cGF0aCBkPSJNMTIgMjJzOC00IDgtMTBWNWwtOC0zLTggM3Y3YzAgNiA4IDEwIDggMTB6Ij48L3BhdGg+PC9zdmc+', 'iconSize': [32, 32]},
    'schanze': {'iconUrl': 'assets/vectors/viereckschanze.svg', 'iconSize': [32, 32]},
    # The user's markers (start, destination, point, find) and the search result: pins anchored at their tip.
    **{f'mk_{k}': {'iconUrl': f'assets/vectors/markers/{k}.svg', 'iconSize': [28, 37], 'iconAnchor': [14, 37],
                   'popupAnchor': [0, -32]} for k in ('start', 'ziel', 'punkt', 'fund', 'suche')},
}

culture_colors = {
    'kelten': '#000000',      # Changed to Black
    'römer': '#007AcC',
    'mittelalter': '#28a745',
    'weltkriege': '#dc2626',
    'modern': '#000000'
}