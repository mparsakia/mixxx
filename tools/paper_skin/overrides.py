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

# --- buttons ------------------------------------------------------------------
# LateNight draws button frames as pictures that stretch with the button, which makes
# uneven edges. Blank them here. The style sheet below draws the border instead.
BTN = f'{OUT}/paper/buttons'
for f in os.listdir(BTN):
    if re.match(r'btn_(embedded|elevated)_', f) and 'library_header' not in f and 'headsplit' not in f:
        open(f'{BTN}/{f}', 'w').write(SVG.format(w=4, h=4, b=''))
    # Active buttons have a light fill here, so their icons must be dark.
    if re.match(r'btn__.*_active\.svg$', f):
        t = open(f'{BTN}/{f}').read()
        t = HEX.sub(lambda m: INK if (c := m.group()[-6:]) and len(m.group()) == 7 and len({c[:2], c[2:4], c[4:]}) == 1 and int(c[:2], 16) > 0x80 else m.group(), t)
        open(f'{BTN}/{f}', 'w').write(t)
for f in ('btn_embedded_headsplit.svg', 'btn_embedded_headsplit_active.svg', 'btn_elevated_headsplit.svg', 'btn_elevated_headsplit_active.svg'):
    if os.path.exists(f'{BTN}/{f}'):
        open(f'{BTN}/{f}', 'w').write(SVG.format(w=48, h=22, b=f'<text x="24" y="15.500" text-anchor="middle" font-family="Open Sans" font-size="11" font-weight="600" fill="{INK if "active" in f else SOFT}">SPLIT</text>'))

# --- knobs and faders ---------------------------------------------------------
def disc(w, h, cx, cy, r):
    return (f'<circle cx="{cx+.8}" cy="{cy+1}" r="{r}" fill="#8c8c8c" fill-opacity=".28"/>'
            f'<circle cx="{cx-.5}" cy="{cy-.5}" r="{r}" fill="#f8f8f8"/><circle cx="{cx}" cy="{cy}" r="{r}" fill="#efefef" stroke="#c6c6c6" stroke-width=".7"/>')
K = f'{OUT}/paper/knobs'
for f in os.listdir(K):
    head = open(f'{K}/{f}').read()[:600]; vb = re.search(r'viewBox="[\d.]+ [\d.]+ ([\d.]+) ([\d.]+)"', head)
    w, h = ((float(vb[1]), float(vb[2])) if vb else tuple(float(re.search(rf'\b{k}="([\d.]+)', head)[1]) for k in ('width', 'height')))
    if f.startswith('knob_bg'):
        cy = {'knob_bg_regular.svg': 20, 'knob_bg_small.svg': 17.5, 'knob_bg_main.svg': 17.5, 'knob_bg_fx.svg': 13}[f]
        open(f'{K}/{f}', 'w').write(SVG.format(w=int(w), h=int(h), b=disc(w, h, w / 2, cy, {'knob_bg_regular.svg': 13, 'knob_bg_fx.svg': 9.5}.get(f, 11))))
    else:
        cx, cy, rad = w / 2, {34: 20, 30: 17.5, 26: 13}[int(h)], {34: 13, 30: 11, 26: 9.5}[int(h)]
        open(f'{K}/{f}', 'w').write(SVG.format(w=int(w), h=int(h), b=f'<rect x="{cx-1.4}" y="{cy-rad+2}" width="2.8" height="{rad*.55:.1f}" rx="1.4" fill="{INK}"/>'))
def cap(w, h, vertical):
    bw, bh = (w - 6, min(h - 6, 16)) if vertical else (min(w - 6, 16), h - 6); x, y = (w - bw) / 2, (h - bh) / 2
    line = f'<rect x="{x+4}" y="{h/2-1.2}" width="{bw-8}" height="2.4" rx="1.2" fill="{INK}"/>' if vertical else f'<rect x="{w/2-1.2}" y="{y+4}" width="2.4" height="{bh-8}" rx="1.2" fill="{INK}"/>'
    return SVG.format(w=w, h=h, b=f'<rect x="{x+.6}" y="{y+1.1}" width="{bw}" height="{bh}" rx="4" fill="#808080" fill-opacity=".35"/><rect x="{x-.9}" y="{y-.9}" width="{bw}" height="{bh}" rx="4" fill="#ffffff"/><rect x="{x}" y="{y}" width="{bw}" height="{bh}" rx="4" fill="#efefef" stroke="#b9b9b9" stroke-width=".6"/>' + line)
S_ = f'{OUT}/paper/sliders'
for f in os.listdir(S_):
    if not f.startswith('knob_'): continue
    head = open(f'{S_}/{f}').read()[:600]; w, h = (float(re.search(rf'\b{k}="([\d.]+)', head)[1]) for k in ('width', 'height'))
    open(f'{S_}/{f}', 'w').write(cap(w, h, w >= h))

# --- mixer: main on the left, headphones on the right, faders in the middle -------
s = open(f'{OUT}/mixer/mixer_main_headphone.xml').read()
main0 = s.rindex('<WidgetGroup>', 0, s.index('<ObjectName>MainControls<')); main1 = s.index('</WidgetGroup><!-- MainControls -->') + len('</WidgetGroup><!-- MainControls -->')
head0 = s.rindex('<WidgetGroup>', 0, s.index('<ObjectName>HeadphoneControls<')); head1 = s.index('</WidgetGroup><!-- HeadphoneControls -->') + len('</WidgetGroup><!-- HeadphoneControls -->')
# A spacer below the main controls matches the one above and centers them.
end = s.rindex('</Children>', 0, main1)
write('mixer/mixer_main.xml', s[:end] + '<WidgetGroup><SizePolicy>min,me</SizePolicy></WidgetGroup></Children>' + s[end + 11:main1] + s[head1:])
write('mixer/mixer_headphone.xml', s[:main0] + s[head0:])
os.remove(f'{OUT}/mixer/mixer_main_headphone.xml')
s = open(f'{OUT}/mixer.xml').read()
s = s.replace('<Template src="skin:/mixer/mixer_main_headphone.xml"/>', '<Template src="skin:/mixer/mixer_headphone.xml"/>')
k = s.rindex('<WidgetGroup>', 0, s.index('<ObjectName>MixerDecks<'))
write('mixer.xml', s[:k] + '<Template src="skin:/mixer/mixer_main.xml"/>\n          ' + s[k:])

# --- room for "124.00" -----------------------------------------------------------
for f in ('decks/rate_controls.xml', 'decks/rate_controls_compact.xml'):
    s = open(f'{OUT}/{f}').read()
    # The number and the wrappers around it all have fixed widths, and each one clips it.
    s, n = re.subn(r'<Size>(?:57|60|62)f,', '<Size>80f,', s); assert n, f
    write(f, s.replace('<Size>40f,22f</Size>', '<Size>48f,22f</Size>', 1))

for f in ('decks/deck_mini.xml', 'decks/row_2_3_TitleArtistTime_compact.xml'):
    s = open(f'{OUT}/{f}').read()
    write(f, re.sub(r'(<ObjectName>BpmText(?:Small)?</ObjectName>(?:(?!<Size>).)*<Size>)(?:5|6)\df,', r'\g<1>76f,', s, flags=re.S))

# --- marker labels sit on a light ground --------------------------------------------
for f in ('decks/overview.xml', 'samplers/overview.xml'):
    s = open(f'{OUT}/{f}').read()
    write(f, re.sub(r'(<(?:Duration)?TextColor>)#(?:FFFFFF|ffffff)', rf'\g<1>{INK}', s).replace('<DisabledColor>#FFFFFF', '<DisabledColor>#a0a0a0')
        .replace('    <DefaultMark>', f'    <LabelBackgroundColor>{INK}</LabelBackgroundColor>\n    <LabelTextColor>#ffffff</LabelTextColor>\n    <DefaultMark>', 1))

for f in ('spinny_mask_12.svg', 'spinny_mask_34.svg'):
    s = open(f'{OUT}/paper/style/{f}').read(); write(f'paper/style/{f}', s.replace(A, SOFT))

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
put('library.xml', [(r'(<TrackTableBackgroundColorOpacity>[^<]*</TrackTableBackgroundColorOpacity>)', r'\1' + BANDS(A)), (r'<LibrarySidebar>\s*</LibrarySidebar>|<LibrarySidebar/>', '<LibrarySidebar><IconDir>skin:/paper/icons</IconDir></LibrarySidebar>')])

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
# Decks 3 and 4 keep plain text; their badges carry the deck color.
s = re.sub(r'([^{}]*#Deck[34][^{}]*)\{([^{}]*)\}', lambda m: m[1] + '{' + m[2].replace(A, INK) + '}', s)
s = re.sub(rf'(stop: [\d.]+ ){A}', r'\g<1>#bdbdbd', s)
EDGE = 'rgba(0, 0, 0, 46)'
frame = f'border: 1px solid {EDGE}; border-image: none; border-radius: 4px;'
# Picture frames become plain borders. The key buttons are the two halves of one button.
s = re.sub(r'border-width: 1px 2px 0px 2px;\s*border-image: url\([^)]*btn_embedded_library[^)]*\)[^;]*;', f'border-image: none; border: 1px solid {EDGE}; border-bottom: none; border-top-left-radius: 4px; border-top-right-radius: 4px;', s)
s = re.sub(r'border-width: 0px 2px 1px 2px;\s*border-image: url\([^)]*btn_embedded_library[^)]*\)[^;]*;', f'border-image: none; border: 1px solid {EDGE}; border-top: none; border-bottom-left-radius: 4px; border-bottom-right-radius: 4px;', s)
s, n = re.subn(r'border-width: [^;]*;\s*border-image: url\([^)]*btn_embedded_(?:grid|library)(?:_active|_disabled)?\.svg\)[^;]*;', frame, s); assert n >= 5, n
s, n = re.subn(r"(margin: 1px;\s*/\*[^*]*\*/\s*)border-radius: 2px;", rf'\1{frame}', s); assert n == 1, n
s, n = re.subn(r"margin: 0px;\s*border-radius: 0px;", 'margin: 0px; border-radius: 4px;', s); assert n >= 1, n
# Small labels need more contrast on a light ground.
for old, new in (('#868686', '#666666'), ('#858585', '#666666'), ('#7c7c7c', '#666666'), ('#9d9d9d', '#6c6c6c'), ('#717171', '#606060')):
    s = re.sub(rf'(?<![-\\w])color: {old}', f'color: {new}', s)
s += f'''
/* ---- Paper overrides ---- */
#SplitCue {{ {frame} }}
/* The play button is three stacked widgets, so only one of them draws the border. */
WPushButton#PlayIndicator, WPushButton#PreviewIndicator[value="0"], WPushButton#Blank, WPushButton#FxExpand, WPushButton#SamplerExpand, WPushButton#BeatgridControlsToggle, WPushButton#StemControlsToggle {{ border: none; }}
#EQKillButtonBox WPushButton[displayValue="1"], #RecFeedback[displayValue="2"], QPushButton#pushButtonRecording:checked {{ color: #ffffff; }}
WBeatSpinBox, #spinBoxTransition, #spinBoxRecentDays {{ {frame} background-color: #f1f1f1; color: {INK}; margin: 1px; padding: 0px 18px 0px 3px; font-weight: 600; }}
#spinBoxTransition, #spinBoxRecentDays {{ height: 20px; }}
WBeatSpinBox:focus, #spinBoxTransition:focus, #spinBoxRecentDays:focus {{ border-image: none; border: 1px solid {A}; }}
WBeatSpinBox::up-button, #spinBoxTransition::up-button, #spinBoxRecentDays::up-button {{ subcontrol-origin: border; subcontrol-position: top right; width: 17px; height: 11px; margin: 1px 1px 0px 0px; border: none; background-color: transparent; }}
WBeatSpinBox::down-button, #spinBoxTransition::down-button, #spinBoxRecentDays::down-button {{ subcontrol-origin: border; subcontrol-position: bottom right; width: 17px; height: 11px; margin: 0px 1px 1px 0px; border: none; background-color: transparent; }}
WBeatSpinBox::up-button:pressed, WBeatSpinBox::down-button:pressed {{ background-color: {LINE}; }}
WBpmEditor QDoubleSpinBox::up-button {{ left: 39px; width: 39px; }}
WBpmEditor QDoubleSpinBox::down-button {{ right: 39px; width: 39px; }}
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
#TitleText {{ font-size: 19px; font-weight: bold; color: {INK}; }}
#ArtistText {{ font-size: 16px; color: {SOFT}; }}
#BpmText {{ padding: 0px 4px; font-size: 18px; font-weight: bold; color: {INK}; }}
'''
open(p, 'w').write(s)

# The focused search box keeps the frame every other field has.
p = f'{OUT}/style_paper.qss'
s = open(p).read() + f"""
WSearchLineEdit {{ border: 1px solid {EDGE}; border-radius: 4px; }}
WSearchLineEdit:focus {{ padding: 2px; border: 1px solid {A}; border-radius: 4px; }}
"""
open(p, 'w').write(s)

# Minute ticks on the overview default to white.
for root, _, files in os.walk(OUT):
    for f in files:
        q = os.path.join(root, f)
        if f.endswith('.xml'):
            s = open(q).read()
            if '<Overview>' in s and '<AxesColor>' not in s:
                open(q, 'w').write(s.replace('<Overview>', '<Overview>\n<AxesColor>#b4b4b4</AxesColor>'))

# --- glass: shallow lift, lit from above ------------------------------------------------
def grad(*stops):
    n = len(stops) - 1
    return 'qlineargradient(x1:0, y1:0, x2:0, y2:1, ' + ', '.join(f'stop:{i / n:g} {c}' for i, c in enumerate(stops)) + ')'

GLASS = grad('rgba(255, 255, 255, 235)', 'rgba(255, 255, 255, 120)', 'rgba(255, 255, 255, 60)')
FIELD = grad('#e9e9e9', '#f6f6f6', '#fafafa')  # inset: shaded at the top edge
PRESSED = grad('#bdbdbd', '#cbcbcb', '#d2d2d2')
RIM = 'border: 1px solid rgba(0, 0, 0, 34); border-top-color: rgba(0, 0, 0, 24); border-bottom-color: rgba(0, 0, 0, 72);'
TINT = {'#e39a2e': ('#f3b85a', '#e39a2e'), '#f2c230': ('#fad763', '#f0bd28'), '#b5281c': ('#cf4a3d', '#b5281c')}

p = f'{OUT}/style_paper.qss'
s = open(p).read()
i = s.index('button background colors')
j = s.index('/*****', i)  # the next section
fills = s[i:j]
fills = re.sub(r'background-color: #e[7-9ab][0-9a-f]{4};', f'background-color: {GLASS};', fills, flags=re.I)
fills = re.sub(r'background-color: #(?:bdbdbd|cfcfcf|868686|9d9d9d);', f'background-color: {PRESSED};', fills)
for c, stops in TINT.items():
    fills = fills.replace(f'background-color: {c};', f'background-color: {grad(*stops)};')
s = s[:i] + fills + s[j:]
s = s.replace(f'border: 1px solid {EDGE}; border-image: none; border-radius: 4px;', f'{RIM} border-image: none; border-radius: 4px;')
s = s.replace('background-color: #f1f1f1; color', f'background-color: {FIELD}; color')
s += f'''
/* Table headers share the button rule, but stay flat. */
WTrackTableViewHeader, WTrackTableViewHeader::section {{ background-color: #eaeaea; }}
#ToolBar WPushButton#GuiToggleButton {{ margin: 0px 1px; }}
#MixerContainer WEffectChainPresetSelector {{ background-color: transparent; }}
{', '.join(f'#DeckCompact{n} #TitleText' for n in range(1, 5))} {{ font-size: 17px; }}
'''
PANEL = grad('#f1f1f1', '#ebebeb', '#e4e4e4')
decks = ', '.join(f'#Deck{k}{n}' for k in ('', 'Compact', 'Mini') for n in range(1, 5))
s += f"""
{decks}, #MixerDecks, #MainControls, #HeadphoneControls {{ background-color: {PANEL}; }}
{decks}, #MixerDecks {{ border-top: 1px solid #fafafa; }}
"""
open(p, 'w').write(s)

# --- one grid for controls that belong together -----------------------------------------
def edit(f, *subs):
    s = open(f'{OUT}/{f}').read()
    for pat, new in subs:
        s, n = re.subn(pat, new, s, flags=re.S); assert n, (f, pat)
    write(f, s)

# Every effect assign button in a row has the width "FX1" needs.
for f in ('fx/assign_buttons.xml', 'fx/assign_buttons_main.xml'):
    edit(f, (r'(name="Width">)\d+', r'\g<1>27'))
# The view toggles share one width.
edit('toolbar.xml', (r'(GuiToggleButton</SetVariable>\s*<SetVariable name="Size">)\d+f', r'\g<1>84f'))
# The beatjump field is exactly as wide as the two buttons below it.
s = open(f'{OUT}/decks/row_5_transportLoopJump.xml').read()
i = s.index('<ObjectName>BeatjumpControls<'); j = s.index('show_beatjump_controls', i)
b = s[i:j].replace('26f,26f', '30f,26f').replace('<MinimumSize>52,52<', '<MinimumSize>60,52<').replace('<MaximumSize>72,26<', '<MaximumSize>60,26<')
write('decks/row_5_transportLoopJump.xml', s[:i] + b + s[j:])
# The leader button lines up with the rate buttons below it.
for f in ('decks/rate_controls.xml', 'decks/rate_controls_compact.xml'):
    edit(f, (r'<Size>22f,22f</Size>', '<Size>24f,22f</Size>'))

# Main and headphone controls sit on the same rows: knobs, then effect buttons.
def gap(h):
    return f'<WidgetGroup><Size>0min,{h}f</Size></WidgetGroup>'
def spacer(lo, hi):
    return rf'<WidgetGroup>\s*<MinimumSize>0,{lo}</MinimumSize>\s*<MaximumSize>,{hi}</MaximumSize>\s*<SizePolicy>min,me</SizePolicy>\s*</WidgetGroup>'
TOP = r'<WidgetGroup>\s*<MinimumSize>0,0</MinimumSize>\s*<!-- <MaximumSize>,20</MaximumSize> -->\s*<SizePolicy>min,me</SizePolicy>\s*</WidgetGroup>'
edit('mixer/mixer_main.xml', (TOP, gap(44)), (spacer(0, 2), gap(4)), (spacer(2, 20), gap(30)))
edit('mixer/mixer_headphone.xml', (TOP, gap(44)), (spacer(0, 5), gap(6)), (spacer(2, 5), gap(6)))
edit('style.qss', (r"(#MainControls,\s*#HeadphoneControls \{\s*qproperty-layoutAlignment: 'AlignHCenter \| )AlignVCenter", r'\g<1>AlignTop'))
