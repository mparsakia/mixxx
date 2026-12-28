"""Draws the Paper skin's sidebar icons."""

import os

# Sidebar icons on a 24-unit grid. Other apps get plain symbols, not their logos.
ICONS = {
    'tracks': '<path d="M9 18V6l10-2v12"/><circle cx="6.5" cy="18" r="2.5"/><circle cx="16.5" cy="16" r="2.5"/>',
    'autodj': '<path d="M4 8h9a4 4 0 0 1 4 4v1M4 16h9"/><path d="M14 11l3 3 3-3M4 12h6"/>',
    'playlist': '<path d="M4 6h16M4 12h9M4 18h9"/><path d="M16.5 12.5v7l4.5-3.5z"/>',
    'crates': '<path d="M4 9h16v10H4zM4 14h16M7 9V5M11 9V5M15 9V5"/>',
    'computer': '<rect x="3.5" y="5" width="17" height="11" rx="1.5"/><path d="M9 20h6M12 16v4"/>',
    'recordings': '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3" fill="COLOUR"/>',
    'history': '<path d="M5 8a8 8 0 1 1-1 5M4 4v4h4M12 8v4.500l3 2"/>',
    'prepare': '<path d="M4 10v4M8 7v10M12 4v16M16 8v8M20 10.500v3"/>',
    'itunes': '<rect x="4" y="4" width="16" height="16" rx="4"/><path d="M10 16V9l5-1v7"/><circle cx="8.700" cy="16" r="1.300"/><circle cx="13.700" cy="15" r="1.300"/>',
    'rekordbox': '<path d="M12 3.500l7.500 4.300v8.400L12 20.500l-7.500-4.300V7.800z"/><circle cx="12" cy="12" r="2.500"/>',
    'serato': '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="2"/><path d="M12 7a5 5 0 0 1 5 5"/>',
    'traktor': '<circle cx="12" cy="12" r="8"/><path d="M12 12l4-4"/><circle cx="12" cy="12" r="1.500"/>',
    'rhythmbox': '<rect x="4" y="8" width="16" height="11" rx="1.500"/><path d="M7 8l9-4M8 15.500h4"/><circle cx="16" cy="13.500" r="1.700"/>',
    'banshee': '<path d="M5 15v-3a7 7 0 0 1 14 0v3"/><rect x="4" y="14" width="3.500" height="5" rx="1"/><rect x="16.500" y="14" width="3.500" height="5" rx="1"/>',
}

def icons(folder, colour):
    os.makedirs(folder)
    for name, body in ICONS.items():
        open(f'{folder}/ic_library_{name}.svg', 'w').write('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">'
            f'<g fill="none" stroke="{colour}" stroke-width="1.800" stroke-linecap="round" stroke-linejoin="round">{body.replace("COLOUR", colour)}</g></svg>')
