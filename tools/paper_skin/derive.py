"""Derives the complete Paper skin from Mixxx's LateNight skin (CC BY-SA 3.0, Mixxx development team).

LateNight supplies every control. This script renames it, maps its PaleMoon artwork and
style sheet to the neutral palette, and then applies the overrides in overrides.py.
"""
import colorsys
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from icons import icons  # noqa: E402

SKINS = os.path.join(HERE, '..', '..', 'res', 'skins')
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(SKINS, 'LateNight')
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(SKINS, 'Paper')
TONES = [(0, .80), (.035, .885), (.06, .906), (.12, .925), (.17, .86), (.25, .80), (.33, .62), (.45, .46), (.55, .36), (.7, .27), (.85, .15), (1, .10)]
def tone(l):
    for (a, x), (b, y) in zip(TONES, TONES[1:]):
        if l <= b: return x + (y - x) * (l - a) / (b - a)
    return TONES[-1][1]
def recolour(h, night=False):
    s = h.lstrip('#'); alpha = ''
    if len(s) == 3: s = ''.join(c * 2 for c in s)
    if len(s) == 8: alpha, s = s[:2], s[2:]
    r, g, b = (int(s[i:i+2], 16) / 255 for i in (0, 2, 4))
    hue, l, sat = colorsys.rgb_to_hls(r, g, b); deg = hue * 360
    if sat < .28 or l < .07 or l > .93:
        if night: return '#' + alpha + s
        v = round(tone(l) * 255); return f'#{alpha}{v:02x}{v:02x}{v:02x}'
    if 70 <= deg < 165: out = 'f2c230'           # on states: yellow
    elif 165 <= deg < 265: out = '1d4fa8'        # deck A and value colours: blue
    elif 15 <= deg < 70: out = 'e39a2e'          # cue and warning: amber
    elif 265 <= deg < 345: out = '7a4fa8'
    else: out = 'b5281c'
    return '#' + alpha + out
HEX = re.compile(r'#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b')
RGBA = re.compile(r'rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)')
def rgba(m):
    r, g, b = (int(v) for v in m.groups()); c = recolour(f'#{r:02x}{g:02x}{b:02x}').lstrip('#')
    return m.group().split('(')[0] + '(' + ', '.join(str(int(c[i:i+2], 16)) for i in (0, 2, 4))
def convert(text): return RGBA.sub(rgba, HEX.sub(lambda m: recolour(m.group()), text))

shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(SRC, OUT, ignore=shutil.ignore_patterns('classic', 'style_classic.qss', 'skin_preview_*'))
os.rename(f'{OUT}/palemoon', f'{OUT}/paper'); os.rename(f'{OUT}/style_palemoon.qss', f'{OUT}/style_paper.qss')
for root, _, files in os.walk(OUT):
    for f in files:
        p = os.path.join(root, f)
        if not f.endswith(('.xml', '.qss', '.svg')): continue
        s = open(p, encoding='utf-8').read()
        s = s.replace('skins:LateNight/', 'skin:/').replace('[LateNight]', '[Paper]').replace('style_palemoon', 'style_paper').replace('/palemoon/', '/paper/').replace('>palemoon<', '>paper<')
        if f.endswith(('.qss', '.svg')): s = convert(s)
        open(p, 'w', encoding='utf-8').write(s)
p = f'{OUT}/skin.xml'; s = open(p, encoding='utf-8').read()
i = s.index('    <Scheme>\n      <Name>Classic</Name>'); j = s.index('</Schemes>')
s = s[:i] + '  ' + s[j:]
s = re.sub(r'(<Schemes>.*?</Schemes>)', lambda m: convert(m.group(1)), s, flags=re.S)
s = s.replace('<Name>PaleMoon</Name>', '<Name>Paper</Name>').replace('<title>LateNight</title>', '<title>Paper</title>')
open(p, 'w', encoding='utf-8').write(s)
with open(os.path.join(HERE, 'overrides.py')) as f:
    exec(f.read())
