"""The Paper look, applied by derive.py on top of the converted LateNight skin.

derive.py runs this file with its own names (OUT, re, os) in scope.
"""
from PIL import Image
INK, SOFT, LINE, BG, WELL = '#1e1e1e', '#585858', '#cecece', '#e7e7e7', '#dfdfdf'
ON, A, B, C, D = '#f2c230', '#1d4fa8', '#b5281c', '#1f7a74', '#7a4fa8'
def put(path, pairs):
    p = f'{OUT}/{path}'; s = open(p, encoding='utf-8').read()
    for pat, new in pairs:
        s, n = re.subn(pat, new, s, flags=re.S)
        assert n, (path, pat)
    open(p, 'w', encoding='utf-8').write(s)
def write(path, s):
    os.makedirs(os.path.dirname(f'{OUT}/{path}'), exist_ok=True); open(f'{OUT}/{path}', 'w', encoding='utf-8').write(s)
SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{b}</svg>'

# --- scheme colours ---------------------------------------------------------
var = lambda n, v: (rf'(<SetVariable name="{n}">)[^<]*', rf'\g<1>{v}')
put('skin.xml', [var('BgColorOverview_12', BG), var('BgColorOverview_34', BG), var('BgColorOverview_SamPre', BG), var('BgColorWaveform_12', WELL), var('BgColorWaveform_34', WELL),
    var('SignalColor_12', A), var('SignalColor_34', C), var('AxesColor', LINE), var('BeatColor', LINE), var('PlayPosColor', INK), var('CueColor', INK), var('LoopColor', ON),
    var('IntroOutroColor', '#8a8a8a'), var('PlayedOverlayColor', '#a8e7e7e7'), var('EndOfTrackColor', '#e39a2e'), var('SlipBorderOutlineColor', '#e39a2e'),
    var('BarBgColor', '#c4c4c4'), var('BarColorVolume', '#8a8a8a'), var('BarColorCrossfader', '#8a8a8a'), var('BarColorPitch', '#8a8a8a'),
    var('ArcColorEq', SOFT), var('ArcColorGain', SOFT), var('ArcColorFx12Quick', A), var('ArcColorFx34', C), var('ArcColorFxParameter', SOFT), var('ArcColorGainLow', '#8a8a8a'), var('ArcColorMstBal', SOFT), var('ArcColorFxMix', SOFT)])

# Extra panels start closed; the top bar opens them.
put('skin.xml', [(rf'(<attribute[^>]*config_key="\[Skin\],{k}"[^>]*>)1<', r'\g<1>0<') for k in ('show_effectrack',)])
put('skin.xml', [(r'<SplitSizes>100,550</SplitSizes>', '<SplitSizes>230,600</SplitSizes>')])

# --- waveforms: bars, one colour per deck ------------------------------------
BANDS = lambda c: ''.join(f'<Signal{k}Color>{v}</Signal{k}Color>' for k, v in (('High', INK), ('Mid', c), ('Low', c), ('RGBHigh', INK), ('RGBMid', c), ('RGBLow', c)))
DECK = '<Variable name="DeckColor"/>'
empty = r'(<Signal(?:RGB)?(?:High|Mid|Low)Color></Signal(?:RGB)?(?:High|Mid|Low)Color>\s*)+'
put('waveform.xml', [(empty, BANDS(DECK) + '<BarPitch>12.5</BarPitch><BarWidth>7</BarWidth>'), (r'<SignalColor><Variable name="SignalColor"/></SignalColor>', f'<SignalColor>{LINE}</SignalColor>'),
    (r'skin:/classic/style/mark_\w+\.svg', ''),
    (r'(<ObjectName>WaveformBox<Variable name="ChanNum"/></ObjectName>.*?<Children>)', r'\1<Label><ObjectName>DeckBadge<Variable name="ChanNum"/></ObjectName><Size>30f,28f</Size><Text><Variable name="DeckLetter"/></Text><Alignment>center</Alignment></Label>')])
s = open(f'{OUT}/waveforms_container.xml').read()
for n, c, l in ((1, A, 'A'), (2, B, 'B'), (3, C, 'C'), (4, D, 'D')):
    s = s.replace(f'<SetVariable name="ChanNum">{n}</SetVariable>', f'<SetVariable name="ChanNum">{n}</SetVariable><SetVariable name="DeckColor">{c}</SetVariable><SetVariable name="DeckLetter">{l}</SetVariable>')
open(f'{OUT}/waveforms_container.xml', 'w').write(s)
s = open(f'{OUT}/skin.xml').read()
for n, c in ((1, A), (2, B), (3, C), (4, D)):
    s = re.sub(rf'(<SetVariable name="ChanNum">{n}</SetVariable>)', rf'\1<SetVariable name="DeckColor">{c}</SetVariable>', s)
open(f'{OUT}/skin.xml', 'w').write(s)
for f in ('decks/overview.xml', 'samplers/overview.xml'):
    s = open(f'{OUT}/{f}').read(); s = re.sub(empty, BANDS(DECK if f.startswith('decks') else SOFT) + '<BarPitch>4</BarPitch><BarWidth>3</BarWidth>', s); open(f'{OUT}/{f}', 'w').write(s)
put('decks/preview_deck.xml', [(r'(<Template src="skin:/decks/overview.xml">)', rf'\1<SetVariable name="DeckColor">{SOFT}</SetVariable>')])

# --- buttons: a soft raised edge, or a pressed-in one when active --------------
def frame(w, h, active):
    r, box = 5, f'x="1.5" y="1.5" width="{w-3}" height="{h-3}"'
    hi, lo = ('#ffffff', '#8c8c8c') if not active else ('#777777', '#ffffff')
    return SVG.format(w=w, h=h, b=
        f'<rect x="2.6" y="2.6" width="{w-3}" height="{h-3}" rx="{r}" fill="none" stroke="{lo}" stroke-opacity=".38" stroke-width="1.6"/>'
        f'<rect x=".7" y=".7" width="{w-3}" height="{h-3}" rx="{r}" fill="none" stroke="{hi}" stroke-opacity=".9" stroke-width="1.3"/>'
        f'<rect {box} rx="{r}" fill="none" stroke="#a9a9a9" stroke-opacity=".55" stroke-width=".7"/>')
D_ = f'{OUT}/paper/buttons'
for f in os.listdir(D_):
    m = re.match(r'btn_(?:embedded|elevated)_(\w+?)(_active)?\.svg$', f)
    if not m or m[1] in ('library_header', 'library_header_sort') or 'spinbox' in f or m[1] in ('pressed',): continue
    head = open(f'{D_}/{f}').read()[:500]; vb = re.search(r'viewBox="[\d.]+ [\d.]+ ([\d.]+) ([\d.]+)"', head)
    w, h = ((float(vb[1]), float(vb[2])) if vb else tuple(float(re.search(rf'\b{k}="([\d.]+)', head)[1]) for k in ('width', 'height')))
    if w > 4: open(f'{D_}/{f}', 'w').write(frame(int(w), int(h), bool(m[2])))
for f in ('spinbox', 'spinbox_autodj', 'spinbox_focus_blue'):
    p = f'{D_}/btn_embedded_{f}.svg'; s = open(p).read(); open(p, 'w').write(s.replace('#1a1a1a', LINE).replace('#cccccc', LINE))

# --- knobs and faders ---------------------------------------------------------
def disc(w, h, cx, cy, r):
    return (f'<circle cx="{cx+1.4}" cy="{cy+1.6}" r="{r}" fill="#8c8c8c" fill-opacity=".35"/><circle cx="{cx+.7}" cy="{cy+.8}" r="{r}" fill="#8c8c8c" fill-opacity=".35"/>'
            f'<circle cx="{cx-.9}" cy="{cy-.9}" r="{r}" fill="#ffffff"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="#ececec"/>')
K = f'{OUT}/paper/knobs'
for f in os.listdir(K):
    head = open(f'{K}/{f}').read()[:600]; vb = re.search(r'viewBox="[\d.]+ [\d.]+ ([\d.]+) ([\d.]+)"', head)
    w, h = ((float(vb[1]), float(vb[2])) if vb else tuple(float(re.search(rf'\b{k}="([\d.]+)', head)[1]) for k in ('width', 'height')))
    if f.startswith('knob_bg'):
        cy = {'knob_bg_regular.svg': 20, 'knob_bg_small.svg': 17.5, 'knob_bg_main.svg': 17.5, 'knob_bg_fx.svg': 13}[f]
        open(f'{K}/{f}', 'w').write(SVG.format(w=int(w), h=int(h), b=disc(w, h, w / 2, cy, {'knob_bg_regular.svg': 13, 'knob_bg_fx.svg': 9.5}.get(f, 11))))
def cap(w, h, vertical):
    bw, bh = (w - 6, min(h - 6, 16)) if vertical else (min(w - 6, 16), h - 6); x, y = (w - bw) / 2, (h - bh) / 2
    line = f'<rect x="{x+4}" y="{h/2-1.2}" width="{bw-8}" height="2.4" rx="1.2" fill="{INK}"/>' if vertical else f'<rect x="{w/2-1.2}" y="{y+4}" width="2.4" height="{bh-8}" rx="1.2" fill="{INK}"/>'
    return SVG.format(w=w, h=h, b=f'<rect x="{x+1.3}" y="{y+1.8}" width="{bw}" height="{bh}" rx="4" fill="#808080" fill-opacity=".45"/><rect x="{x-.9}" y="{y-.9}" width="{bw}" height="{bh}" rx="4" fill="#ffffff"/><rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="4" fill="#efefef" stroke="#b9b9b9" stroke-width=".6"/>' + line)
S_ = f'{OUT}/paper/sliders'
for f in os.listdir(S_):
    if not f.startswith('knob_'): continue
    head = open(f'{S_}/{f}').read()[:600]; w, h = (float(re.search(rf'\b{k}="([\d.]+)', head)[1]) for k in ('width', 'height'))
    open(f'{S_}/{f}', 'w').write(cap(w, h, w >= h))

# --- meters are bitmaps --------------------------------------------------------
for f in os.listdir(f'{OUT}/paper/style'):
    if f.startswith('vu_') and f.endswith('.png'):
        im = Image.open(f'{OUT}/paper/style/{f}').convert('RGBA'); active = 'active' in f; w, h = im.size
        for y in range(h):
            share = 1 - y / max(1, h - 1)
            col = (B if share > .92 else ON if share > .78 else SOFT) if 'level' in f else B
            c = tuple(int((col if active else LINE)[i:i+2], 16) for i in (1, 3, 5))
            for x in range(w): im.putpixel((x, y), (*c, 255))
        im.save(f'{OUT}/paper/style/{f}')

# --- sidebar icons -------------------------------------------------------------
icons(f'{OUT}/paper/icons', SOFT)
put('library.xml', [(r'<LibrarySidebar>\s*</LibrarySidebar>|<LibrarySidebar/>', '<LibrarySidebar><IconDir>skin:/paper/icons</IconDir></LibrarySidebar>')])

# --- style sheet -----------------------------------------------------------------
p = f'{OUT}/style_paper.qss'; s = open(p).read()
s = s.replace(f'selection-background-color: {A}', f'selection-background-color: {LINE}')
def soften(m):
    sel, body = m.group(1), m.group(2)
    if re.search(r'Library|QTreeView|QTable|QMenu|QComboBox|Selector|QAbstract|:selected|Sidebar', sel): body = re.sub(rf'(background(?:-color)?: ){A}', rf'\g<1>{LINE}', body)
    return sel + '{' + body + '}'
s = re.sub(r'([^{}]+)\{([^{}]*)\}', soften, s)
s = re.sub(rf'(?<![-\w])color: {ON}', f'color: {INK}', s)
s = re.sub(rf'background-color: {A}', 'background-color: #bdbdbd', s)
# Active buttons are light here, so their labels must be dark.
s = re.sub(r'([^{}]*displayValue="[1-9]"[^{}]*)\{([^{}]*)\}', lambda m: m[1] + '{' + re.sub(r'(?<![-\w])color: [^;]+', f'color: {INK}', m[2]) + '}', s)
s = s.replace('background-color: #717171', 'background-color: #cfcfcf')
s += f'''
/* ---- Paper overrides ---- */
WPushButton, WHotcueButton, WEffectPushButton, WCueButton {{ border-radius: 5px; }}
#DeckBadge1, #DeckBadge2, #DeckBadge3, #DeckBadge4 {{ color: {BG}; font-size: 17px; font-weight: bold; border-radius: 7px; margin: 0 5px 0 3px; }}
#DeckBadge1 {{ background-color: {A}; }} #DeckBadge2 {{ background-color: {B}; }} #DeckBadge3 {{ background-color: {C}; }} #DeckBadge4 {{ background-color: {D}; }}
WTrackTableView, WLibraryTableView {{ gridline-color: {LINE}; font-size: 14px; }}
QTableView::item {{ border-bottom: 1px solid {LINE}; }}
QTableView::item:selected {{ background-color: {LINE}; color: {INK}; }}
WTrackTableView QHeaderView, WLibraryTableView QHeaderView {{ qproperty-minimumSectionSize: 36; qproperty-defaultSectionSize: 36; }}
WTrackTableView WTrackTableViewHeader {{ qproperty-minimumSectionSize: 24; qproperty-defaultSectionSize: 100; }}
WLibrarySidebar::item {{ padding: 6px 2px; }}
WLibrarySidebar::item:selected {{ background-color: {LINE}; color: {INK}; }}
WSearchLineEdit {{ border-radius: 8px; }}
#GuiToggleButton, #SkinSettingsToggle, #FxAssignButtons WPushButton, #GuiToggleButton[displayValue="1"], #FxAssignButtons WPushButton[displayValue="1"] {{ color: {INK}; }}
#TitleText {{ font-size: 21px; font-weight: bold; color: {INK}; }}
#ArtistText {{ font-size: 16px; color: {SOFT}; }}
#BpmText {{ font-size: 20px; font-weight: bold; color: {INK}; }}
'''
open(p, 'w').write(s)
