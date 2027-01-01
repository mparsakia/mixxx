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
    var('IntroOutroColor', '#8a8a8a'), var('PlayedOverlayColor', '#a8e7e7e7'), var('EndOfTrackColor', '#c11f12'), var('SlipBorderOutlineColor', '#e39a2e'),
    var('BarBgColor', '#c4c4c4'), var('BarColorVolume', '#8a8a8a'), var('BarColorCrossfader', '#8a8a8a'), var('BarColorPitch', '#8a8a8a'),
    var('ArcColorEq', SOFT), var('ArcColorGain', SOFT), var('ArcColorFx12Quick', A), var('ArcColorFx34', C), var('ArcColorFxParameter', SOFT), var('ArcColorGainLow', '#8a8a8a'), var('ArcColorMstBal', SOFT), var('ArcColorFxMix', SOFT)])

# Extra panels start closed; the top bar opens them.
put('skin.xml', [(rf'(<attribute[^>]*config_key="\[Skin\],{k}"[^>]*>)1<', r'\g<1>0<') for k in ('show_effectrack',)])
put('skin.xml', [(r'<SplitSizes>100,550</SplitSizes>', '<SplitSizes>230,600</SplitSizes>')])

# --- waveforms: bars ---------------------------------------------------------
BANDS = lambda c: ''.join(f'<Signal{k}Color>{v}</Signal{k}Color>' for k, v in (('High', INK), ('Mid', c), ('Low', c), ('RGBHigh', INK), ('RGBMid', c), ('RGBLow', c)))
empty = r'(<Signal(?:RGB)?(?:High|Mid|Low)Color></Signal(?:RGB)?(?:High|Mid|Low)Color>\s*)+'
mix = lambda c, bg, k: '#' + ''.join(f'{round(int(c[i:i + 2], 16) * k + int(bg[i:i + 2], 16) * (1 - k)):02x}' for i in (1, 3, 5))
# The big waveforms are stacked bars: left goes up and right goes down, each with low at the
# center, then mid, then high. The colors
# are the same on every deck, because the position already tells which deck a waveform is.
LOW, MID, HIGH, BADGE = '#2456c4', '#f0973a', '#2fb0a8', '#3a3f4a'
LANE = ''.join(f'<Signal{p}{k}Color>{c}</Signal{p}{k}Color>' for p in ('', 'RGB') for k, c in (('High', HIGH), ('Mid', MID), ('Low', LOW)))
put('waveform.xml', [(empty, LANE + '<BarPitch>6.25</BarPitch><BarWidth>3.75</BarWidth><BarStackBackground>#efefef</BarStackBackground>'), (r'<SignalColor><Variable name="SignalColor"/></SignalColor>', f'<SignalColor>{LINE}</SignalColor>'),
    (r'skin:/classic/style/mark_\w+\.svg', ''),
    (r'(<ObjectName>WaveformBox<Variable name="ChanNum"/></ObjectName>.*?<Children>)', r'\1<Label><ObjectName>DeckBadge<Variable name="ChanNum"/></ObjectName><Size>30f,28f</Size><Text><Variable name="DeckLetter"/></Text><Alignment>center</Alignment></Label>')])
s = open(f'{OUT}/waveforms_container.xml').read()
for n, l in enumerate('ABCD', 1):
    s = s.replace(f'<SetVariable name="ChanNum">{n}</SetVariable>', f'<SetVariable name="ChanNum">{n}</SetVariable><SetVariable name="DeckLetter">{l}</SetVariable>')
open(f'{OUT}/waveforms_container.xml', 'w').write(s)
# The overviews of the decks, the preview deck and the samplers are stacked in the same way.
for f in ('decks/overview.xml', 'samplers/overview.xml'):
    s = open(f'{OUT}/{f}').read(); s = re.sub(empty, LANE + '<BarPitch>4</BarPitch><BarWidth>3</BarWidth><BarStack>true</BarStack>', s); open(f'{OUT}/{f}', 'w').write(s)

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
/* The play button is three stacked widgets, so only one of them shows a border.
   The orange layers need a rounded border of their own, or Qt fills their square corners too. */
WPushButton#PlayIndicator, WPushButton#PreviewIndicator[value="0"], WPushButton#Blank, WPushButton#FxExpand, WPushButton#SamplerExpand, WPushButton#BeatgridControlsToggle, WPushButton#StemControlsToggle {{ border: 1px solid transparent; border-radius: 4px; }}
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
#DeckBadge1, #DeckBadge2, #DeckBadge3, #DeckBadge4 {{ background-color: {BADGE}; }}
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

# --- flat fills: a control stands out by its tone and rim, never by a gradient ----------
KEY = '#fbfbfb'      # raised: buttons
FIELD = '#e3e3e3'    # recessed: number and text fields
PRESSED = '#cdcdcd'
RIM = 'border: 1px solid rgba(0, 0, 0, 34); border-top-color: rgba(0, 0, 0, 24); border-bottom-color: rgba(0, 0, 0, 72);'

p = f'{OUT}/style_paper.qss'
s = open(p).read()
i = s.index('button background colors')
j = s.index('/*****', i)  # the next section
fills = s[i:j]
fills = re.sub(r'background-color: #e[7-9ab][0-9a-f]{4};', f'background-color: {KEY};', fills, flags=re.I)
fills = re.sub(r'background-color: #(?:bdbdbd|cfcfcf|868686|9d9d9d);', f'background-color: {PRESSED};', fills)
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
open(p, 'w').write(s)

# --- surfaces ---------------------------------------------------------------------------
# There are three: the canvas, the panels on it, and the library sheet below them.
CANVAS, PANEL = '#dcdcdc', '#efefef'
SHEET = PANEL  # the library is a panel like the others; only its rows are lighter
s = open(p).read()
i = s.index('container background colors & borders')
j = s.index('/************** Mixer ***', i)
# Nested containers used to have a fill and four edge colors each. They keep their sizes only.
box = s[i:j]
box = re.sub(r'(border(?:-(?:top|right|bottom|left))?:\s*1px solid) #[0-9a-f]{6}', r'\1 transparent', box, flags=re.I)
box = re.sub(r'background-color: #[de][0-9a-f]{5};', 'background-color: transparent;', box, flags=re.I)
s = s[:i] + box + s[j:]
i = s.index('/************** Library ***')
s = s[:i] + re.sub(r'#(?:e[3-9a-f][0-9a-f]{4})', SHEET, s[i:], flags=re.I)
decks = [f'#Deck{k}{n}' for k in ('', 'Compact', 'Mini') for n in range(1, 5)]
meters = ', '.join([f'#VuMeterDeck{n}_Compact' for n in range(1, 5)] + ['#VuMeterMain_Compact'])
fx = [f'#FxUnit{n}' for n in range(1, 5)]
panels = ', '.join(decks + fx + ['#MixerContainer', '#WaveformsContainer', '#Sampler', '#SamplerMini', '#MicAuxUnit', '#MicAuxAddFrame', '#MicDuckingContainer'])
s += f"""
#SkinContainer, #ToolBar, #WaveformSplitter, #WaveformSplitter::handle, #DecksMixerContainer {{ background-color: {CANVAS}; }}
{panels} {{ background-color: {PANEL}; border: 1px solid rgba(0, 0, 0, 30); border-radius: 8px; margin: 2px; }}
{', '.join(decks)} {{ padding: 3px 5px 4px 5px; }}
{', '.join(fx)} {{ padding: 1px 5px; }}
#WaveformsContainer {{ padding: 4px; margin: 2px 2px 0px 2px; }}
#MixerDecks, #MainControls, #HeadphoneControls, {meters} {{ background-color: transparent; border: none; }}
#DeckRateSeparator, #DeckRateSeparatorCompact, #MainMixerSeparator, #MainHeadphoneSeparator {{ border-color: transparent; }}
WStarRating, #OverviewBox, #OverviewBoxMini {{ background-color: {PANEL}; }}
#WaveformSplitter::handle {{ height: 7px; border: none; }}
#LibrarySingleton, #LibrarySplitter, #LibrarySplitter::handle, #SidebarCoverSplitter, #SidebarCoverSplitter::handle, #LibSidebarContainer, #SidebarBox, #SearchLineBox, #LibExpandBox, #PreviewDeck, #LibraryFeatureControls, WLibrary {{ background-color: {SHEET}; border-color: {SHEET}; }}
#LibrarySingleton {{ margin-top: 5px; border-top: 1px solid rgba(0, 0, 0, 60); }}
WTrackTableView, WLibraryTextBrowser, WLibrarySidebar {{ background-color: {SHEET}; alternate-background-color: {SHEET}; border: 1px solid {SHEET}; }}
WTrackTableViewHeader, WTrackTableViewHeader::section {{ background-color: {SHEET}; }}
WSearchLineEdit {{ background-color: {FIELD}; }}
#SkinSettings, #SkinSettings WLabel {{ background-color: {PANEL}; }}
#MainMenu, #MainMenu::item {{ background-color: {CANVAS}; }}
#MixerContainer {{ padding: 0px 8px; }}
#VuMeterBox, #VuMeterBoxMain, #VuMeterBoxMainSingle, #LatencyMeterBox {{ background-color: #d6d6d6; }}
#LibraryContainer QScrollBar:vertical, #LibraryContainer QScrollBar:horizontal, #LibraryContainer QScrollBar::add-page, #LibraryContainer QScrollBar::sub-page {{ background-color: {SHEET}; border: none; }}
#LibraryContainer QScrollBar:vertical {{ width: 11px; }}
#LibraryContainer QScrollBar:horizontal {{ height: 11px; }}
#LibraryContainer QScrollBar::handle:vertical, #LibraryContainer QScrollBar::handle:horizontal {{ background-color: #c6c6c6; border: none; border-radius: 3px; margin: 1px; }}
"""
open(p, 'w').write(s)
# The waveforms are painted straight on their panel.
s = open(f'{OUT}/skin.xml').read()
s = re.sub(r'(<SetVariable name="BgColor(?:Waveform|Overview)?(?:_\d+)?">)#[0-9a-fA-F]{6}', rf'\g<1>{PANEL}', s)
s = re.sub(r'(name="PlayedOverlayColor">#a8)[0-9a-f]{6}', rf'\g<1>{PANEL[1:]}', s)
write('skin.xml', s)

# --- one grid for controls that belong together -----------------------------------------
def edit(f, *subs):
    s = open(f'{OUT}/{f}').read()
    for pat, new in subs:
        s, n = re.subn(pat, new, s, flags=re.S); assert n, (f, pat)
    write(f, s)

# Every effect assign button in a row has the width "FX1" needs.
for f in ('fx/assign_buttons.xml', 'fx/assign_buttons_main.xml'):
    edit(f, (r'(name="Width">)\d+', r'\g<1>29'))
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
edit('mixer/mixer_main.xml', (TOP, gap(30)), (spacer(0, 2), gap(4)), (spacer(2, 20), gap(30)))
edit('mixer/mixer_headphone.xml', (TOP, gap(30)), (spacer(0, 5), gap(6)), (spacer(2, 5), gap(6)))
edit('style.qss', (r"(#MainControls,\s*#HeadphoneControls \{\s*qproperty-layoutAlignment: 'AlignHCenter \| )AlignVCenter", r'\g<1>AlignTop'))

# The effect buttons of the main and headphone outputs form a 2 x 2 block.
s = open(f'{OUT}/fx/assign_buttons_main.xml').read()
a = s.index('<WidgetGroup>', s.index('<ObjectName>AlignLeft<')); b = s.index('</WidgetGroup>', a) + len('</WidgetGroup>')
row = s[a:b]
units = re.findall(r'<Template src="skin:/fx/assign_button.xml">.*?</Template>', row, flags=re.S)
assert len(units) == 4
head, tail = row[:row.index(units[0])], row[row.index(units[3]) + len(units[3]):]
write('fx/assign_buttons_main.xml', s[:a] + head + units[0] + units[1] + tail + '<WidgetGroup><Size>0min,2f</Size></WidgetGroup>' + head + units[2] + units[3] + tail + s[b:])

# The space this frees goes to a longer crossfader. The channel strips move apart by the
# same amount, so the filter menus stay under their knobs.
XF = 164
ticks = ''.join(f'<rect x="{x - .5:g}" y="{20 - h}" width="1" height="{2 * h}" fill="#a6a6a6"/>' for x, h in ((9.5, 11), (XF * .29, 7), (XF / 2, 11), (XF * .71, 7), (XF - 9.5, 11)))
groove = f'<rect x="7" y="17.5" width="{XF - 14}" height="4" rx="2" fill="{PANEL}"/><rect x="7" y="18" width="{XF - 14}" height="3" rx="1.5" fill="#bdbdbd"/>'
write('paper/sliders/slider_crossfader.svg', SVG.format(w=XF, h=40, b=ticks + groove))
edit('mixer/singletons.xml', (r'<Size>115f,40f</Size>', f'<Size>{XF}f,40f</Size>'))
half = gap(0).replace('0min,0f', f'{(XF - 115) // 2 - 9}f,0min')
edit('mixer/mixer_2decks.xml', (r'(<WidgetGroup><!-- Pfl \+ VU -->)', half + r'\1'), (r'(<Template src="skin:/mixer/channel_right.xml">)', half + r'\1'))

# --- segmented meters -------------------------------------------------------------------
# Every segment is SEG_ON pixels of light and SEG - SEG_ON pixels of gap. The peak light is
# the top segment, so a deck meter has 19 + 1 segments. Mixxx reads the pitch from
# <SegmentLength>; without that support the meter still draws, but lights partial segments.
SEG, SEG_ON = 5, 3
METERS = {'deck': (8, 19, PANEL), 'preview': (6, 5, SHEET), 'micaux': (6, 9, PANEL), 'sampler': (6, 10, PANEL)}
RED, AMBER, LIT, UNLIT = '#c11f12', '#eda020', '#1f9d4d', '#d3d3d3'
def segments(colors, width, ground):
    im = Image.new('RGBA', (width, SEG * len(colors)), rgb(ground))
    for i, c in enumerate(colors):
        for y in range(SEG_ON):
            for x in range(width):
                corner = x in (0, width - 1) and y in (0, SEG_ON - 1)
                im.putpixel((x, i * SEG + y), rgb(mix(c, ground, .2) if corner else c))
    return im
def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
for size, (width, count, ground) in METERS.items():
    hot, warm = max(1, round(count * .11)), max(2, round(count * .21))
    lit = [RED] * hot + [AMBER] * warm + [LIT] * (count - hot - warm)
    for f in os.listdir(f'{OUT}/paper/style'):
        if f.startswith(f'vu_{size}_'):
            on = 'active' in f
            colors = (lit if on else [UNLIT] * count) if '_level_' in f else [RED if on else UNLIT]
            segments(colors, width, ground).save(f'{OUT}/paper/style/{f}')
for f in ('mixer/vumeter_single.xml', 'mixer/vumeter_main.xml'):
    edit(f, (r'<PeakHoldSize>\d+</PeakHoldSize>', f'<PeakHoldSize>{SEG}</PeakHoldSize><SegmentLength>{SEG}</SegmentLength>'))

# Left and right touch. The round ends of their segments leave a notch between them.
# The deck meters show left and right, like the main meter.
s = open(f'{OUT}/mixer/vumeter_main.xml').read()
s = s.replace('A stereo meter for the Main VU level', 'A stereo meter for the VU level of a deck')
s = s.replace('[Main],', '<Variable name="Group"/>,').replace('>main_VuMeterL<', '>channel_VuMeter<').replace('>main_VuMeterR<', '>channel_VuMeter<')
s = re.sub(r'>main_peak_indicator_(?:left|right)<', '>channel_peak_indicator<', s)
write('mixer/vumeter_deck.xml', s)
for f in ('mixer/singletons.xml', 'mixer/vumeters_compact.xml'):
    edit(f, (r'skin:/mixer/vumeter_single\.xml', 'skin:/mixer/vumeter_deck.xml'))
edit('mixer/mixer_2decks.xml', (r'(<WidgetGroup><Size>)7f(,0min</Size></WidgetGroup>)', r'\g<1>15f\2'))
# Each headphone button sits above the meter of its deck: the meters are 31px apart, so the
# buttons are 62px apart. MAIN has none.
edit('mixer/mixer_2decks.xml', (r'<ObjectName></ObjectName>(\s*<Layout>horizontal</Layout>\s*<Size>)0min,26f', r'<ObjectName>AlignHCenter</ObjectName>\g<1>93f,26f'), (r'<WidgetGroup><Size>3f,0min</Size></WidgetGroup>', gap(0).replace('0min,0f', '36f,0min')), (r'(93f,26f</Size>\s*<Children>)', r'\g<1>' + gap(0).replace('0min,0f', '2f,0min')))
# Names above the three meters. Each label is as wide as the distance between two meters.
name = lambda t: f'<Label><ObjectName>MeterLabel</ObjectName><Size>31f,12f</Size><Alignment>center</Alignment><Text>{t}</Text></Label>'
edit('mixer/mixer_2decks.xml', (r'<WidgetGroup><Size>1min,13f</Size></WidgetGroup>', f'<WidgetGroup><ObjectName>AlignHCenter</ObjectName><Layout>horizontal</Layout><Size>93f,12f</Size><Children>{name("A")}{name("MAIN")}{name("B")}</Children></WidgetGroup>'))
edit('style.qss', (r"(gap in between clipping and Vu level \*/\s*qproperty-layoutSpacing: )2", r'\g<1>0'))

# --- vinyl ------------------------------------------------------------------------------
DISC, GROOVE, PLAY = '#dedede', '#d0d0d0', '#1f9d4d'
rings = ''.join(f'<circle cx="50" cy="50" r="{r}" fill="none" stroke="{GROOVE}" stroke-width=".8"/>' for r in (41, 35.5, 30, 24.5))
write('paper/style/spinny_bg.svg', SVG.format(w=100, h=100, b=f'<rect width="100" height="100" fill="{PANEL}"/><circle cx="50" cy="50" r="46.5" fill="{DISC}" stroke="#bdbdbd" stroke-width="1.8"/>{rings}<circle cx="50" cy="50" r="16" fill="#f7f7f7" stroke="#c6c6c6" stroke-width="1"/>'))
for f in ('spinny_mask_12.svg', 'spinny_mask_34.svg'):
    write(f'paper/style/{f}', SVG.format(w=100, h=100, b=f'<path fill-rule="evenodd" fill="{PANEL}" d="M0 0H100V100H0ZM50 1.5A48.5 48.5 0 1 0 50 98.5A48.5 48.5 0 1 0 50 1.5Z"/><circle cx="50" cy="50" r="2.6" fill="#8a8a8a"/>'))
# The needle has to stand out from the vinyl and from any cover art, so it has a dark outline
# and a soft shadow. Qt draws no blur filters, so the shadow is a stack of translucent outlines.
def needle(c):
    pill = lambda grow, fill, extra='': f'<rect x="{51.7 - grow:g}" y="{6.7 - grow:g}" width="{6.6 + 2 * grow:g}" height="{32.6 + 2 * grow:g}" rx="{3.3 + grow:g}" fill="{fill}"{extra}/>'
    shadow = ''.join(pill(g, '#000000', ' fill-opacity=".11"') for g in (4.4, 3.7, 3, 2.3))
    return SVG.format(w=110, h=110, b=shadow + pill(1.3, '#2b2b2b') + pill(0, c))
IDLE = '#9a9a9a'
write('paper/style/spinny_indicator.svg', needle(IDLE))
write('paper/style/spinny_indicator_playing.svg', needle('#ffffff'))
write('paper/style/spinny_indicator_ghost.svg', needle('#e39a2e'))
for root, _, files in os.walk(OUT):
    for f in files:
        if f.endswith('.xml'):
            q = os.path.relpath(os.path.join(root, f), OUT)
            s = open(f'{OUT}/{q}').read()
            t = re.sub(r'(<PathForeground>)([^\n]*?)spinny_indicator\.svg</PathForeground>', r'\g<0><PathForegroundPlaying>\2spinny_indicator_playing.svg</PathForegroundPlaying><CoverDim>0.4</CoverDim>', s)
            if t != s: write(q, t)

# --- one gap between all panels, and one kind of scrollbar --------------------------------
# The gap is 3px. Margins meet as 1 + 2, and the window padding completes the outer edges.
MARGIN = '1px 2px 2px 1px'
s = open(p).read()
bars = '#LibraryContainer QScrollBar', 'WEffectSelector QAbstractScrollArea QScrollBar', 'WEffectChainPresetSelector QAbstractScrollArea QScrollBar', 'WEffectChainPresetButton QMenu QAbstractScrollArea QScrollBar', 'WSearchLineEdit QAbstractScrollArea QScrollBar', 'QScrollBar'
each = lambda *parts: ', '.join(b + part for b in bars for part in parts)
s += f"""
#SkinContainer {{ padding: 0px 1px 1px 2px; }}
{panels}, #LibrarySingleton, #SkinSettings {{ margin: {MARGIN}; }}
#SamplerRow, #MicRack, #AuxRack {{ qproperty-layoutSpacing: 0; margin: 0px; }}
#SkinSettingsContainer {{ margin: 0px; }}
#SkinSettings {{ border: 1px solid rgba(0, 0, 0, 30); border-radius: 8px; padding: 3px 5px; }}
/* Qt widens the grab area of a splitter handle only if it is 1px thin. */
#WaveformsContainer {{ margin: 1px 2px 1px 1px; }}
#WaveformSplitter::handle {{ height: 1px; image: none; }}
#LibrarySingleton {{ padding: 6px; border: 1px solid rgba(0, 0, 0, 30); border-radius: 8px; }}
/* The container and the library inside it have the same name. */
#LibrarySingleton #LibrarySingleton {{ margin: 0px; padding: 0px; border: none; }}
WLibrary, #LibrarySplitter::handle, #SidebarBox {{ border: none; }}
#VuMeterBox, #VuMeterBoxMain, #VuMeterBoxMainSingle {{ background-color: transparent; padding: 0px; }}
#VuMeterBoxMain {{ qproperty-layoutSpacing: 0; }}
#MeterLabel {{ font-size: 9px; font-weight: bold; color: #6c6c6c; }}
{meters} {{ background-color: {PANEL}; border: 1px solid rgba(0, 0, 0, 30); border-radius: 8px; margin: {MARGIN}; padding: 4px 6px; }}
{each(':vertical', ':horizontal')} {{ background: transparent; border: none; padding: 0px; margin: 0px; }}
{each(':vertical')} {{ width: 10px; }}
{each(':horizontal')} {{ height: 10px; }}
{each('::add-page', '::sub-page')} {{ background: transparent; border: none; }}
{each('::handle:vertical')} {{ background-color: #bdbdbd; border: none; border-radius: 3px; margin: 2px; min-height: 28px; }}
{each('::handle:horizontal')} {{ background-color: #bdbdbd; border: none; border-radius: 3px; margin: 2px; min-width: 28px; }}
{each('::handle:hover', '::handle:pressed')} {{ background-color: #8f8f8f; }}
"""
open(p, 'w').write(s)
edit('skin_settings.xml', (r'<Size>240f,1me</Size>', '<Size>248f,1me</Size>'))

# An active kill button keeps its letter, in white. All active effect units look the same.
s = open(p).read()
for band in ('High', 'Mid', 'Low'):
    m = re.search(rf'#EQKillButton_{band}\[displayValue="0"\] \{{\s*image: url\(skin:/([^)]+)\)', s); assert m, band
    icon = m[1]
    t = open(f'{OUT}/{icon}').read()
    t, n = re.subn(r'#[0-9a-fA-F]{6}', '#ffffff', t); assert n, icon
    on = icon.replace('.svg', '_on.svg')
    write(on, t)
    s += f'#EQKillButton_{band}[displayValue="1"] {{ image: url(skin:/{on}) no-repeat center center; }}\n'
s += f'#FxAssignButton3[displayValue="1"], #FxAssignButton4[displayValue="1"] {{ background-color: {ON}; }}\n'
open(p, 'w').write(s)

# The orange layers of the play button stay inside its outline.
s = open(p).read()
s += """
WPushButton#PlayIndicator[displayValue="1"], WPushButton#PreviewIndicator[value="1"], WPushButton#PlayDeck[displayValue="1"], WPushButton#PlayDeckMini[displayValue="1"] {
  border: 1px solid #cf8c2a; border-bottom-color: #b0761f; border-radius: 4px;
}
"""
open(p, 'w').write(s)
# Saved loops: dark icon, like the numbers on the other active hotcues.
for n in range(1, 9):
    for f in (f'btn__{n}_loop.svg', f'btn__{n}_loop_dark.svg'):
        t = open(f'{BTN}/{f}').read()
        write(f'paper/buttons/{f}', re.sub(r'#[0-9a-fA-F]{6}', INK, t))

# --- buttons never touch: 2px between neighbors, as in the transport row --------------------
# The margin comes out of the button, so these boxes are 2px wider than what they show.
for f in ('decks/rate_controls.xml', 'decks/rate_controls_compact.xml'):
    edit(f, (r'<Size>48f,22f</Size>', '<Size>52f,22f</Size>'), (r'<Size>24f,22f</Size>', '<Size>26f,22f</Size>'))
s = open(p).read()
s += f"""
#FxAssignButtons WPushButton, WPushButton#SyncDeck, WPushButton#SyncLeader, #ToolBar WPushButton, #VinylControls WPushButton, #SamplerSettings WPushButton, #SamplerSettingsMini WPushButton {{ margin: 0px 1px; }}
#KeyControls WPushButton#KeyUp, #KeyControls WPushButton#KeyDown {{ {RIM} border-image: none; border-radius: 3px; }}
#SyncBox {{ margin: 2px 0px 1px 3px; }}
"""
open(p, 'w').write(s)

# Keyboard focus in the library: a soft gray outline that is round like the panels.
s = open(p).read()
s += """
WTrackTableView:focus, WLibrarySidebar:focus, WLibraryTextBrowser:focus { border: 1px solid #c4c4c4; border-radius: 6px; }
/* The focused cell: the blue of pressed buttons, translucent, so that it tints any row. */
WTrackTableView, WTrackTableView QCheckBox:focus, WTrackTableView::item:!selected:focus { outline: 1px solid rgba(45, 95, 180, 110); }
WTrackTableView { qproperty-focusBorderColor: rgba(45, 95, 180, 110); }
"""
open(p, 'w').write(s)

# Table headers: the color of the panels, closed off by one line across the whole table.
# The line belongs to the header itself, so that it continues past the last column.
s = open(p).read()
s += f"""
WTrackTableViewHeader {{ background-color: {PANEL}; border: none; border-bottom: 1px solid #bcbcbc; }}
WTrackTableViewHeader::section {{ background-color: {PANEL}; border-image: none; border: none; border-right: 1px solid #d6d6d6; padding: 3px 4px; }}
WTrackTableViewHeader::up-arrow, WTrackTableViewHeader::down-arrow {{ background-color: {PANEL}; }}
"""
open(p, 'w').write(s)

# --- meters: left and right form one solid row of segments --------------------------------
# Only the outer ends are round. The two channels still move on their own.
width, count, ground = METERS['deck']
for f in os.listdir(f'{OUT}/paper/style'):
    if f.startswith('vu_deck_') and not re.search('_(left|right)_', f):
        im = Image.open(f'{OUT}/paper/style/{f}')
        inner = im.crop((3, 0, 4, im.height))
        for side, x in (('left', width - 1), ('right', 0)):
            half = im.copy()
            half.paste(inner, (x, 0))
            half.save(f"{OUT}/paper/style/{f.replace('vu_deck_', f'vu_deck_{side}_')}")
for f in ('mixer/vumeter_main.xml', 'mixer/vumeter_deck.xml'):
    s = open(f'{OUT}/{f}').read()
    i = s.index('<!-- Right -->')
    write(f, s[:i].replace('/vu_deck_', '/vu_deck_left_') + s[i:].replace('/vu_deck_', '/vu_deck_right_'))

# --- buffer meter: the segments of the volume meters, in quiet grays --------------------------
# It is background information. As in the volume meters, the last segment is a separate light:
# it shows an audio overload.
QUIET, QUIET_OFF = ['#9c9c9c'] * 8 + ['#cdb380'] * 2 + ['#c28f87'] * 1, '#cfcfcf'
def pips(colors, f):
    segments(colors[::-1], 8, CANVAS).transpose(Image.Transpose.ROTATE_270).save(f'{OUT}/paper/style/{f}')
pips(QUIET, 'latency_over.png')
pips([QUIET_OFF] * len(QUIET), 'latency_bg.png')
pips(['#c28f87'], 'latency_overload_on.png')
# At rest it is a darker gray, so that it reads as the end of the scale. Red means overload.
pips(['#a9a9a9'], 'latency_overload_off.png')
s = open(f'{OUT}/toolbar.xml').read()
i = s.index('<ObjectName>LatencyBatteryContainer</ObjectName>')
a = s.index('<Children>', i) + len('<Children>')
b = s.index('</WidgetGroup><!-- LatencyBatteryContainer -->', a)
group = s[a:b]
meter = re.search(r'<WidgetGroup>\s*<ObjectName>LatencyMeterBox</ObjectName>.*?</WidgetGroup><!-- LatencyMeterBox -->', group, re.S)[0]
label = re.search(r'<Label>.*?</Label>', group, re.S)[0]
overload = re.search(r'<Connection>\s*<ConfigKey>\[App\],audio_latency_overload</ConfigKey>.*?</Connection>', meter, re.S)[0]
meter = meter.replace(overload, '')
meter, n = re.subn(r'<Size>61f,7f</Size>', '<Size>55f,8f</Size>', meter); assert n == 1
meter, n = re.subn(r'<Size>59f,5f</Size>', '<Size>55f,8f</Size>', meter); assert n == 1
meter, n = re.subn(r'<PeakHoldSize>5</PeakHoldSize>', f'<PeakHoldSize>{SEG}</PeakHoldSize><SegmentLength>{SEG}</SegmentLength>', meter); assert n == 1
label = label.replace('<Size>0min,10f</Size>', '<Size>44f,16f</Size>').replace('Buffer %', 'BUFFER')
light = f"""<StatusLight>
  <TooltipId>audio_latency_and_overload_indicator</TooltipId>
  <Size>5f,8f</Size>
  <PathBack>skin:/paper/style/latency_overload_off.png</PathBack>
  <PathStatusLight>skin:/paper/style/latency_overload_on.png</PathStatusLight>
  <Connection><ConfigKey>[App],audio_latency_overload</ConfigKey></Connection>
</StatusLight>"""
s = s[:a] + label + meter + light + '</Children>' + s[b:]
write('toolbar.xml', s)

# --- pressed buttons and the track table ----------------------------
s = open(p).read()
# Gray on gray looks disabled, so "on" is a tinted pane in the color of selected rows.
ON_PANE = 'background-color: #cddaf0; border: 1px solid #8ba5cf; border-top-color: #7590bd;'
s = s.replace(f'background-color: {PRESSED};', ON_PANE)
ROW, ROW_ALT, ROW_ON = '#f8f8f8', '#f5f5f5', '#d9e1ee'
ROW_LINE = '#e6e6e6'
s = s.replace('background-color: #cecece;', f'background-color: {ROW_ON};')
s += f"""
/* The digits sit above the middle of their line. */
#ClockWidget {{ padding-top: 1px; }}
#LatencyBatteryContainer {{ qproperty-layoutAlignment: 'AlignVCenter'; qproperty-layoutSpacing: 0; }}
#LatencyMeterBox, #LatencyMeterBox[highlight="0"], #LatencyMeterBox[highlight="1"] {{ background-color: transparent; border: none; }}
#LatencyLabel {{ color: #8c8c8c; font-size: 10px; font-weight: bold; }}
/* No padding, so that header, rows and scrollbar touch the border. A radius of up to 3px
   leaves their square corners inside of it. */
WTrackTableView {{ border: 1px solid #d9d9d9; border-radius: 3px; padding: 0px; margin: 0px; }}
WTrackTableView:focus {{ border: 1px solid #c6c6c6; border-radius: 3px; padding: 0px; }}
/* The scrollbars continue the header around the rows. */
#LibraryContainer WTrackTableView QScrollBar:vertical {{ background-color: {PANEL}; border: none; border-left: 1px solid #d9d9d9; width: 11px; }}
#LibraryContainer WTrackTableView QScrollBar:horizontal {{ background-color: {PANEL}; border: none; border-top: 1px solid #d9d9d9; height: 11px; }}
WTrackTableView::corner, WTrackTableView QAbstractScrollArea::corner {{ background-color: {PANEL}; border: none; }}
WTrackTableViewHeader {{ border-bottom: 1px solid #d0d0d0; margin: 0px; padding: 0px; }}
WTrackTableView {{ qproperty-extendedRowLineColor: {ROW_LINE}; background-color: {ROW}; alternate-background-color: {ROW_ALT}; }}
WTrackTableViewHeader {{ border-radius: 0px; border-bottom-right-radius: 0px; qproperty-boldSortedColumn: true; }}
"""
open(p, 'w').write(s)

# --- crossfader assignment: three labeled choices, with the active one lit ---------------------
# L and R are the sides of the crossfader, the middle is "not on the crossfader".
# The template has one invisible button over each third, so each third can be clicked.
def assign(active, slots, w):
    h, sw = 30, w / len(slots)
    glyph = {'L': 'M-3 -5V5H4', '-': 'M-3.5 0H3.5', 'R': 'M-3.5 5V-5H.5A2.9 2.9 0 0 1 .5 .8H-3.5M.3 .8L4 5'}
    b = f'<rect x="1" y="3" width="{w - 2}" height="24" rx="6" fill="{KEY}" stroke="#bdbdbd" stroke-width="1.5"/>'
    for i, k in enumerate(slots):
        lit = k == active
        if lit:
            # The middle has no effect on the sound, so only L and R stand out.
            fill = ON if k != '-' else '#d6d6d6' if len(slots) > 1 else KEY
            b += f'<rect x="{i * sw + 2}" y="4" width="{sw - 4}" height="22" rx="5" fill="{fill}"/>'
        b += f'<path transform="translate({i * sw + sw / 2} 15) scale(1.05)" d="{glyph[k]}" fill="none" stroke="{INK if lit and slots != "-" else "#8c8c8c"}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
    return SVG.format(w=w, h=h, b=b)
for side, k in (('left', 'L'), ('mid', '-'), ('right', 'R')):
    for kind in ('default', 'warning'):
        write(f'paper/buttons/btn__xfader_deck_{side}_{kind}.svg', assign(k, 'L-R', 66))
# Samplers have room for one letter only.
for side, k in (('left', 'L'), ('main', '-'), ('right', 'R')):
    write(f'paper/buttons/btn__xfader_sampler_{side}.svg', assign(k, k, 34))

# --- buffer meter: label above the segments ----------------------------
s = open(f'{OUT}/toolbar.xml').read()
i = s.index('<ObjectName>LatencyBatteryContainer</ObjectName>')
b = s.index('</Children></WidgetGroup><!-- LatencyBatteryContainer -->', i)
t = s[i:b]
def one(t, a, b):
    assert t.count(a) == 1, (t.count(a), a)
    return t.replace(a, b)
t = one(t, '<Layout>horizontal</Layout>', '<Layout>vertical</Layout>')
t = one(t, '<Size>44f,16f</Size>', '<Size>60f,11f</Size>')
t = one(t, '</Label><WidgetGroup>', '</Label><WidgetGroup><Layout>horizontal</Layout><SizePolicy>min,min</SizePolicy><Children><WidgetGroup>')
s = s[:i] + t + '</Children></WidgetGroup>' + s[b:]
write('toolbar.xml', s)

# --- library sidebar: a preview player above the navigation -------------------------------------
# First row: cover, title and artist, BPM and key. Second row: the controls.
def visible(key, negate=False, persist=False):
    t, k = '<Transform><Not/></Transform>' if negate else '', ' persist="true"' if persist else ''
    return f'<Connection><ConfigKey{k}>{key}</ConfigKey>{t}<BindProperty>visible</BindProperty></Connection>'
def box(name, layout, policy, *children, extra=''):
    return f'<WidgetGroup><ObjectName>{name}</ObjectName><Layout>{layout}</Layout><SizePolicy>{policy}</SizePolicy><Children>{"".join(children)}</Children>{extra}</WidgetGroup>\n'
LOADED = '[PreviewDeck1],track_loaded'
SHOW_DECK = visible('[Skin],show_preview_decks')
s = open(f'{OUT}/decks/preview_deck.xml').read()
def part(name, end):
    return re.search(rf'<WidgetGroup>\s*<ObjectName>{name}</ObjectName>.*?</WidgetGroup>{end}', s, re.S)[0]
play, overview = part('PreviewPlayBox', '<!-- PreviewPlayBox -->'), part('OverviewBox', '<!-- OverviewBox -->')
eject, meter = part('PreviewEjectBox', '<!-- PreviewEjectBox -->'), part('PreviewVuMeter', '')
gain = one(re.search(r'<SliderComposed>.*?</SliderComposed>', s, re.S)[0], '10f,54f', '10f,30f')
names = part('PreviewDeckTextBoxBox', '<!-- PreviewDeckTextBox -->')
bpm = re.search(r'<Number>.*?</Number>', names, re.S)[0]
title = one(one(names, bpm, ''), '<Property>info</Property>', '<Property>titleInfo</Property>')
artist = '<TrackProperty><ObjectName>PreviewArtist</ObjectName><TooltipId>text</TooltipId><Size>0me,18f</Size><Elide>right</Elide><Group>[PreviewDeck1]</Group><Property>artist</Property></TrackProperty>'
key = '<Key><ObjectName>PreviewKey</ObjectName><TooltipId>track_key</TooltipId><Group>[PreviewDeck1]</Group><Size>52f,18f</Size><Alignment>right</Alignment><Elide>right</Elide><Connection><ConfigKey>[PreviewDeck1],visual_key</ConfigKey></Connection>' + visible(LOADED) + '</Key>'
# The cover of the previewed track, or of the selected one while the preview deck is empty.
size = '<Size>38f,38f</Size>'
cover = f'<CoverArt>{size}{visible(LOADED, True)}</CoverArt><CoverArt><Group>[PreviewDeck1]</Group>{size}{visible(LOADED)}</CoverArt>'
write('decks/preview_deck.xml', '<Template>\n<SetVariable name="Group">[PreviewDeck1]</SetVariable><SetVariable name="Type">preview</SetVariable>\n' + box('PreviewBlock', 'vertical', 'me,f',
    box('PreviewInfo', 'horizontal', 'me,max',
        box('CoverBox', 'vertical', 'f,f', cover, extra=visible('[Skin],show_library_coverart', persist=True)),
        box('PreviewNames', 'vertical', 'me,max', title, artist, extra=SHOW_DECK),
        box('PreviewFacts', 'vertical', 'min,max', one(bpm, '45f,20f', '52f,20f'), key, extra=SHOW_DECK)).replace('<SizePolicy>me,max</SizePolicy>', '<Size>1me,38f</Size>', 1),
    box('PreviewDeck', 'horizontal', 'me,max', one(play, '34f,34f', '30f,30f'), one(overview, '0me,34f', '0me,30f'), eject, meter, gain, extra=SHOW_DECK).replace('<SizePolicy>me,max</SizePolicy>', '<Size>1me,32f</Size>', 1)) + '</Template>\n')
s = open(f'{OUT}/library.xml').read()
split = re.search(r'<Splitter>\s*<ObjectName>SidebarCoverSplitter</ObjectName>.*?</Splitter><!-- SidebarCoverSplitter -->', s, re.S)[0]
s = one(s, split, re.search(r'<WidgetGroup>\s*<ObjectName>SidebarBox</ObjectName>.*?</WidgetGroup>', split, re.S)[0])
write('library.xml', s)

s = open(p).read()
s += f"""
#LatencyLabel {{ font-size: 9px; margin: 0px; padding: 0px; }}
#PreviewBlock, #CoverBox, #PreviewInfo, #PreviewNames, #PreviewFacts {{ background-color: transparent; border: none; margin: 0px; padding: 0px; }}
#PreviewBlock {{ qproperty-layoutSpacing: 5; margin: 0px 2px 6px 3px; }}
#PreviewInfo {{ qproperty-layoutSpacing: 6; }}
#PreviewDeck {{ margin: 0px; padding: 0px; border: none; qproperty-layoutSpacing: 3; }}
#PreviewEjectBox {{ padding: 0px; }}
/* An empty preview deck shows where its waveform will be. */
#PreviewDeck #OverviewBox {{ margin: 0px; border: 1px solid #dcdcdc; border-radius: 4px; background-color: #e8e8e8; }}
/* The highlight is a rounded pane around icon and name; the arrow stays outside of it. */
WLibrarySidebar::item {{ padding: 5px 4px; border: 1px solid transparent; border-radius: 6px; }}
WLibrarySidebar::item:hover:!selected {{ background-color: #e3e3e3; border: 1px solid #e3e3e3; }}
WLibrarySidebar::item:selected {{ background-color: {ROW_ON}; border: 1px solid {ROW_ON}; }}
WLibrarySidebar[dragHover="true"]::item:hover {{ border: 1px solid {A}; }}
WLibrarySidebar:focus {{ border: 1px solid #d9d9d9; border-radius: 6px; }}
/* Qt fills the space of the arrow like the item, so the arrow covers that again. */
{', '.join(f'WLibrarySidebar::branch:{o}:{c}has-children:{b}has-siblings{t}' for t in ('', ':selected', ':hover') for o in ('open', 'closed') for c in ('', '!') for b in ('', '!'))} {{ background-color: {PANEL}; }}
"""
open(p, 'w').write(s)

# --- effect assignment: one label above the 2 x 2 block, or a prefix on every button -----------
s = open(f'{OUT}/fx/assign_buttons_main.xml').read()
s = one(s, '            <SetVariable name="Text">&#8202;FX&#8202;</SetVariable>\n', '')
s = one(s, '<ObjectName>AlignLeft</ObjectName>\n    <Layout>vertical</Layout>\n    <SizePolicy>max,max</SizePolicy>\n    <Children>', '''<ObjectName>AlignLeft</ObjectName>
    <Layout>vertical</Layout>
    <SizePolicy>max,max</SizePolicy>
    <Children>
      <Label>
        <ObjectName>KnobLabel</ObjectName>
        <Size>58f,14f</Size>
        <Alignment>center</Alignment>
        <Text>FX</Text>
      </Label>''')
write('fx/assign_buttons_main.xml', s)
edit('fx/assign_buttons.xml',
     (r'&#8202;FX&#8202;', '&#8202;FX'),
     (r'(<SetVariable name="FxUnit">[2-4]</SetVariable>\s*<SetVariable name="Width">29</SetVariable>)(?=\s*</Template>)', r'\1<SetVariable name="Text">&#8202;FX</SetVariable>'))

# --- mixer: the effect menu looks like a menu, and the crossfader side is always visible ---
# The crossfader side of each deck is visible, because many controllers have a switch for it and
# the screen has to show its position. A skin setting hides it. Even then it shows for every deck
# that is not on its usual side: otherwise a deck could ignore the crossfader without a visible reason.
SIDES = '[Skin],show_xfader_sides'
SIDE_BUTTON = box('XfaderSide', 'vertical', 'min,min', '<Template src="skin:/controls/button_xfader_deck.xml"/>', extra='%s')
moved = '<Connection><ConfigKey><Variable name="Group"/>,orientation</ConfigKey><Transform><IsEqual><Variable name="HomeSide"/></IsEqual><Not/></Transform><BindProperty>visible</BindProperty></Connection>'
write('controls/xfader_side.xml', '<Template>\n' + box('XfaderSides', 'vertical', 'min,min', SIDE_BUTTON % visible(SIDES), box('XfaderSides', 'vertical', 'min,min', SIDE_BUTTON % moved, extra=visible(SIDES, True))) + '</Template>\n')
HOME = lambda m: m[0] + f'<SetVariable name="HomeSide">{0 if m[1] == "default" else 2}</SetVariable>'
for f in ('mixer/mixer_2decks.xml', 'mixer/mixer_4decks.xml'):
    s = open(f'{OUT}/{f}').read()
    s, n = re.subn(r'<SetVariable name="xfaderLeft">(default|warning)</SetVariable>', HOME, s); assert n >= 2
    write(f, s.replace('skin:/controls/button_xfader_deck.xml', 'skin:/controls/xfader_side.xml'))
# Both effect menus stay below their knobs.
edit('mixer/mixer_2decks.xml', (r'(<!-- xfader switch -->\s*<WidgetGroup>\s*<Layout>horizontal</Layout>\s*<SizePolicy>)min,min', r'\1min,me'))
edit('mixer/channel_4decks.xml', (r'skin:/controls/button_xfader_deck\.xml', 'skin:/controls/xfader_side.xml'))
edit('skin.xml', (r'(<attribute persist="true" config_key="\[Skin\],show_xfader">1</attribute>)', rf'\1\n      <attribute persist="true" config_key="{SIDES}">1</attribute>'))
edit('skin_settings.xml', (r'(<Template src="skin:/helpers/skin_settings_button_2state.xml">\s*<SetVariable name="Text">)Crossfader(</SetVariable>\s*<SetVariable name="Setting">)\[Skin\],show_xfader(</SetVariable>\s*</Template>)',
    lambda m: m[0] + f'{m[1]}Crossfader Side of Each Deck{m[2]}{SIDES}{m[3]}'))
s = open(p).read()
MENU = [f'WEffectChainPresetSelector#{k}' for k in ('QuickEffectSelectorLeft', 'QuickEffectSelectorRight', 'StemQuickEffectSelector')]
s += f"""
{', '.join(MENU)} {{ background-color: {KEY}; {RIM} border-radius: 4px; padding: 0px 0px 0px 4px; text-align: left; }}
{', '.join(m + '::drop-down' for m in MENU)} {{ subcontrol-origin: border; subcontrol-position: right center; width: 14px; }}
{', '.join(m + '::down-arrow' for m in MENU)} {{ width: 9px; height: 14px; }}
#XfaderSides, #XfaderSide {{ background-color: transparent; border: none; margin: 0px; padding: 0px; qproperty-layoutAlignment: 'AlignHCenter'; }}
#PreviewTitle {{ font-weight: bold; }}
#PreviewArtist, #PreviewKey {{ color: #6c6c6c; padding-left: 1px; }}
"""
open(p, 'w').write(s)

# --- effect units: the FX1 box is a button like its neighbors ----------------------------------
for n, d in ((0, 'M4 7.5L8 11.5L12 7.5'), (1, 'M4 10.5L8 6.5L12 10.5')):
    write(f'paper/buttons/btn__fx_expand_{n}.svg', SVG.format(w=16, h=18, b=f'<path d="{d}" fill="none" stroke="#585858" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'))
# Two even chevrons between the three effects. The originals are lit from one side.
write('paper/style/fx_flow_vertical.svg', SVG.format(w=90, h=154, b=''.join(f'<path d="M33 {y}L45 {y + 6}L57 {y}" fill="none" stroke="#bdbdbd" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>' for y in (47, 99))))
s = open(p).read()
s += f"""
/* The overlay takes the clicks and lies above the label, so the frame belongs to the label's box. */
WPushButton#FxExpandOverlay {{ background-color: transparent; border: none; }}
#FxUnitHeader {{ background-color: {KEY}; {RIM} border-radius: 4px; padding: 0px; margin: 4px 1px 6px 1px; min-height: 22px; max-height: 22px; }}
WPushButton#FxExpand, WPushButton#FxExpand[value="0"], WPushButton#FxExpand[value="1"] {{ background-color: transparent; border: none; margin: 0px 3px 1px 0px; }}
#FxExpand[value="0"] {{ image: url(skin:/paper/buttons/btn__fx_expand_0.svg) no-repeat center center; }}
#FxExpand[value="1"] {{ image: url(skin:/paper/buttons/btn__fx_expand_1.svg) no-repeat center center; }}
WLabel#FxUnitLabel {{ font-size: 13px; font-weight: bold; color: #585858; margin-right: 2px; }}
#FxSlotsExpanded, #FxUnitControlsExpanded, #FxParametersContainer {{ background-color: transparent; }}
"""
open(p, 'w').write(s)

# The rows of the track table are separated by a hint of a line and a hint of a tone.
s = open(p).read()
s += f"""
WTrackTableView, WLibraryTableView {{ gridline-color: {ROW_LINE}; }}
QTableView::item {{ border-bottom: 1px solid {ROW_LINE}; }}
"""
open(p, 'w').write(s)

# --- library: the overview column shows the sections of a track, in the color of the leading band
s = open(f'{OUT}/library.xml').read()
i, j = s.index('<Library>'), s.index('</Library>')
s = s[:i] + re.sub(r'(?:<Signal(?:RGB)?(?:High|Mid|Low)Color>[^<]*</Signal(?:RGB)?(?:High|Mid|Low)Color>)+', LANE + '<OverviewBarPitch>3</OverviewBarPitch>', s[i:j], count=1) + s[j:]
write('library.xml', s)

# --- all panels open: details that only show with four decks, four effect units and samplers ---
# Every channel of the four-deck mixer has the letter of its deck above it.
s = open(f'{OUT}/mixer/mixer_4decks.xml').read()
for n, l in enumerate('ABCD', 1):
    s = one(s, f'<SetVariable name="ChanNum">{n}</SetVariable>', f'<SetVariable name="ChanNum">{n}</SetVariable><SetVariable name="DeckLetter">{l}</SetVariable>')
write('mixer/mixer_4decks.xml', s)
s = open(f'{OUT}/mixer/channel_4decks.xml').read()
gain = '<WidgetGroup>\n        <ObjectName>AlignRight</ObjectName>'
i = s.index(gain)
s = s[:i] + """<WidgetGroup><ObjectName>AlignRight</ObjectName><Layout>horizontal</Layout><SizePolicy>min,max</SizePolicy><Children>
        <Label><ObjectName>KnobLabel</ObjectName><Size>40f,13f</Size><Alignment>center</Alignment><Text><Variable name="DeckLetter"/></Text></Label>
        <WidgetGroup><Size>2f,0min</Size></WidgetGroup>
      </Children></WidgetGroup>
      """ + s[i:]
write('mixer/channel_4decks.xml', s)
# The super knobs of all effect units have one color.
edit('skin.xml', (r'(<SetVariable name="ArcColorFx34">)[^<]*', rf'\g<1>{A}'))
s = open(p).read()
s += f"""
#SamplerTitleBpmSeparator, #SamplerGainPflVu_Container, #SamplerGainPflVu {{ border: none; background-color: transparent; background-image: none; }}
WEffectSelector::item:selected, WEffectChainPresetSelector::item:selected, WEffectSelector::item:checked:selected, WEffectChainPresetSelector::item:checked:selected, #fadeModeCombobox::item:checked:selected, WSearchLineEdit::item:checked:selected, WEffectChainPresetButton QMenu::item:selected, #fadeModeCombobox::item:selected, WSearchLineEdit::item:selected {{ background-color: {ROW_ON}; }}
"""
open(p, 'w').write(s)

# --- deck: the key controls in one row, note, key, down, up ------------------------------------
# The original stacks two small buttons. Side by side each one is as tall as its neighbors.
s = open(f'{OUT}/decks/key_controls.xml').read()
i = s.index('<WidgetGroup>\n            <ObjectName>KeyUpDown</ObjectName>')
j = s.index('</WidgetGroup><!-- KeyUpDown -->') + len('</WidgetGroup><!-- KeyUpDown -->')
up, down = re.findall(r'<Template src="skin:/controls/button_2state_right\.xml">.*?</Template>', s[i:j], re.S)
assert 'pitch_up<' in up and 'pitch_down<' in down
s = s[:i] + (down + '\n\n          ' + up).replace('20f,10f', '24f,20f') + s[j:]
s = one(s, '<Elide>right</Elide>\n            <Connection>', '<Elide>right</Elide>\n            <Alignment>center</Alignment>\n            <Connection>')
write('decks/key_controls.xml', s.replace('<MaximumSize>111,</MaximumSize>', '<MaximumSize>142,</MaximumSize>'))
edit('decks/row_1_keyVinylFx.xml', (r'<MaximumSize>111,</MaximumSize>', '<MaximumSize>142,</MaximumSize>'))
for name, d in (('down', 'M12 5.5V14.5L6 10Z'), ('up', 'M8 5.5V14.5L14 10Z')):
    for state, c in (('', '#585858'), ('_active', INK)):
        write(f'paper/buttons/btn__key_{name}{state}.svg', SVG.format(w=20, h=20, b=f'<path d="{d}" fill="{c}" stroke="{c}" stroke-width="1" stroke-linejoin="round"/>'))
s = open(p).read()
s += """
#KeyControls WPushButton#KeyUp, #KeyControls WPushButton#KeyDown { margin: 0px 1px; border-radius: 4px; }
/* With all panels open the list gives way, or it would cut off the preview deck above it. */
WLibrarySidebar { min-height: 24px; }
"""
open(p, 'w').write(s)

# --- number boxes: raised like the buttons next to them ----------------------------------------
s = open(p).read()
s += f"""
WBeatSpinBox, #spinBoxTransition, #spinBoxRecentDays {{ {RIM} border-image: none; border-radius: 4px; background-color: {KEY}; }}
WBeatSpinBox:focus, #spinBoxTransition:focus, #spinBoxRecentDays:focus {{ border: 1px solid {A}; }}
WBeatSpinBox::up-button, WBeatSpinBox::down-button, #spinBoxTransition::up-button, #spinBoxTransition::down-button, #spinBoxRecentDays::up-button, #spinBoxRecentDays::down-button {{ background-color: transparent; }}
WBeatSpinBox::up-button:pressed, WBeatSpinBox::down-button:pressed, #spinBoxTransition::up-button:pressed, #spinBoxTransition::down-button:pressed, #spinBoxRecentDays::up-button:pressed, #spinBoxRecentDays::down-button:pressed {{ background-color: {ROW_ON}; border: none; }}
"""
open(p, 'w').write(s)

# --- icons: no pale outline --------------------------------------------------------------------
# LateNight draws a dark halo around its icons. Recolored it is pale, and shows as a second edge.
from xml.etree import ElementTree as ET
ET.register_namespace('', 'http://www.w3.org/2000/svg')
def style_of(e, key):
    m = re.search(rf'(?:^|;)\s*{key}:\s*([^;]+)', e.get('style', ''))
    return (m[1] if m else e.get(key, '')).strip()
def pale(c): return bool(re.fullmatch(r'#([c-d][0-9a-f])\1\1', c.lower()))
def drop_halo(path):
    tree = ET.parse(path); root = tree.getroot()
    parent = {c: q for q in root.iter() for c in q}
    def inherited(e, key):
        while e is not None:
            v = style_of(e, key)
            if v: return v
            e = parent.get(e)
        return ''
    shapes = [e for e in root.iter() if e.tag.split('}')[-1] in ('path', 'rect', 'circle', 'ellipse', 'polygon', 'polyline', 'line')]
    halo = [e for e in shapes if pale(inherited(e, 'stroke'))]
    # Only the copies without a color of their own are halos. An icon always keeps its other shapes.
    copies = [e for e in halo if inherited(e, 'fill') in ('', 'none') or pale(inherited(e, 'fill'))]
    if not halo or len(copies) == len(shapes): return False
    for e in halo:
        if e in copies: parent[e].remove(e)
        else: e.set('style', re.sub(r'(^|;)\s*stroke:[^;]*', '', e.get('style', '')) + ';stroke:none')
    tree.write(path, encoding='unicode')
    return True
for f in sorted(os.listdir(f'{OUT}/paper/buttons')):
    if f.startswith('btn__') and f.endswith('.svg') and 'clear_search' not in f and 'checkbox' not in f: drop_halo(f'{OUT}/paper/buttons/{f}')

# --- deck options: one set of icons, gray while off and dark while on --------------------------
def icon(b): return f'<svg width="42" height="36" viewBox="0 0 21 18" xmlns="http://www.w3.org/2000/svg">{b}</svg>\n'
LINE_ICON = 'fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"'
OPTIONS = {
    'slip': ('<path d="M2.5 4H11.5L7 13.5Z" fill="{c}" stroke="{c}" stroke-linejoin="round"/><path d="M14 4.4H18.4L13.7 13.4L11.6 9.6" ' + LINE_ICON + '/>',) * 2,
    'quantize': ('<path d="M12.5 4H9a5 5 0 0 0 0 10H12.5V11H9a2 2 0 0 1 0-4H12.5ZM14 4H17V7H14ZM14 11H17V14H14Z" fill="{c}"/>',) * 2,
    'beat_curpos': ('<path d="M3 4H5V10H3ZM3 12H5V14H3ZM7.5 4H9.5V14H7.5ZM12 4H14V14H12ZM16.5 4H18.5V14H16.5Z" fill="{c}"/>',) * 2,
    'eject': ('<path d="M10.5 4L16 10H5Z" fill="{c}" stroke="{c}" stroke-linejoin="round"/><path d="M4.5 12.5H16.5V14.5H4.5Z" fill="{c}"/>',) * 2,
    'repeat': ('<path d="M4 8.5V8a3 3 0 0 1 3-3H14M17 9.5V10a3 3 0 0 1-3 3H7" ' + LINE_ICON + '/><path d="M13.5 2L17.5 5L13.5 8ZM7.5 10L3.5 13L7.5 16Z" fill="{c}"/>',) * 2,
    # The open padlock is off, the closed one is on.
    'keylock': tuple('<path d="M5 8H16V15H5Z" fill="{c}" stroke="{c}" stroke-linejoin="round"/><path d="' + d + '" ' + LINE_ICON + '/>'
                     for d in ('M13.5 8V5.5a3 3 0 0 0-5.8-1', 'M7.5 8V5.5a3 3 0 0 1 6 0V8')),
}
for name, (off, on) in OPTIONS.items():
    assert os.path.exists(f'{OUT}/paper/buttons/btn__{name}.svg'), name
    write(f'paper/buttons/btn__{name}.svg', icon(off.format(c='#a2a2a2')))
    for d in ('12', '34'): write(f'paper/buttons/btn__{name}_active_{d}.svg', icon(on.format(c=INK)))

# --- one orange for everything that is switched on ---------------------------------------------
PRESSED = '#e39a2e'
for root, _, files in os.walk(OUT):
    for f in files:
        q = os.path.relpath(os.path.join(root, f), OUT)
        if f.endswith('.qss') or q.startswith('paper/buttons/') or q.startswith('misc_res/'):
            if not f.endswith(('.qss', '.svg')): continue
            t = open(f'{OUT}/{q}').read()
            if ON in t.lower(): write(q, re.sub(ON, PRESSED, t, flags=re.I))

# Menu check boxes are white; without a fill of their own they were black.
BOX = '<rect x="2.5" y="2.5" width="15" height="15" rx="2.5" fill="#ffffff" stroke="#9a9a9a"/>'
TICK = f'<path d="M5.8 10.4L8.6 13.2L14.2 6.4" fill="none" stroke="{A}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
for name, b in (('menu_checkbox', BOX), ('menu_checkbox_checked', BOX + TICK)):
    write(f'paper/buttons/btn__{name}.svg', SVG.format(w=40, h=40, b=b).replace('viewBox="0 0 40 40"', 'viewBox="0 0 20 20"'))
s = open(f'{OUT}/paper/buttons/btn__lib_checkbox.svg').read()
write('paper/buttons/btn__lib_checkbox.svg', one(one(s, 'stroke="#d0d0d0"', 'fill="#ffffff" stroke="#9a9a9a"'), ' style="paint-order:markers fill stroke"', ''))

# --- four deck mixer: the fader handles clear the meters, and the filter menus do not touch ----
s = open(p).read()
s += """
#VuMeterChannel_4Decks { margin: 6px 0px 6px 3px; }
#MixerChannel_4Decks WEffectChainPresetSelector#QuickEffectSelectorLeft { margin: 0px 1px; }
"""
open(p, 'w').write(s)

# --- track time: darker, and red when the track is about to end --------------------------------
WARN = '<Connection><ConfigKey><Variable name="Group"/>,end_of_track</ConfigKey><BindProperty>highlight</BindProperty></Connection>'
for f in ('decks/row_2_3_TitleArtistTime.xml', 'decks/row_2_3_TitleArtistTime_compact.xml', 'decks/deck_mini.xml'):
    s = open(f'{OUT}/{f}').read()
    s, n = re.subn(r'(<NumberPos>(?:(?!</NumberPos>).)*?)(</NumberPos>)', rf'\1{WARN}\2', s, flags=re.S); assert n == 1, f
    write(f, s)
s = open(p).read()
s += f"""
WNumberPos#PlayPositionText, WNumberPos#PlayPositionTextSmall {{ color: {INK}; font-weight: 600; }}
WNumberPos#PlayPositionText[highlight="1"], WNumberPos#PlayPositionTextSmall[highlight="1"] {{ color: {RED}; }}
"""
open(p, 'w').write(s)

# --- effect units 3 and 4 look like 1 and 2, and effect parameter switches are orange ----------
# Orange changes what the audience hears. The original colors the units differently.
s = open(p).read()
like = [m[0] for m in re.finditer(r'#FxUnit1 #(?:FxUnitLabel|FxUnitControllerInputIndicator|FxSuperLinkButton)\[[^{}]*\{[^{}]*\}', s)]
assert len(like) == 6, len(like)
s += '\n' + '\n'.join(like).replace('#FxUnit1', '#FxUnit3').replace('#FxUnit2', '#FxUnit4') + f"""
#FxUnit3 #FxToggleButton[displayValue="1"], #FxUnit4 #FxToggleButton[displayValue="1"], #FxParameterButton[displayValue="1"] {{ background-color: {PRESSED}; {RIM} }}
#FxUnit3 #FxSuperLinkButton[value="1"], #FxUnit4 #FxSuperLinkButton[value="1"] {{ {RIM} }}
"""
open(p, 'w').write(s)

# Labels of effect parameters are tall enough for letters like g and p.
for f in ('fx/parameter_knob.xml', 'fx/parameter_button.xml'):
    edit(f, (r'<MinimumSize>40,10</MinimumSize>', '<MinimumSize>40,13</MinimumSize>'), (r'<MaximumSize>(60|58),10</MaximumSize>', r'<MaximumSize>\1,13</MaximumSize>'))

# --- mixer: the gaps shrink on small screens ---------------------------------------------------
# The gap has the size of its content, but the layout may make it smaller than that.
def soft(w):
    return f'<WidgetGroup><SizePolicy>max,min</SizePolicy><MinimumSize>2,1</MinimumSize><Layout>horizontal</Layout><Children><WidgetGroup><Size>{w}f,0min</Size></WidgetGroup></Children></WidgetGroup>'
s = open(f'{OUT}/mixer/mixer_2decks.xml').read()
hard = '<WidgetGroup><Size>15f,0min</Size></WidgetGroup>'
for follows in ('<WidgetGroup><!-- Pfl + VU -->', '<Template src="skin:/mixer/channel_right.xml">'):
    s = one(s, hard + follows, soft(15) + follows)
write('mixer/mixer_2decks.xml', s)
for f in ('mixer/mixer_main.xml', 'mixer/mixer_headphone.xml'):
    edit(f, (r'35f,30f', '30f,30f'))
s = open(p).read()
s += """
#MainControls, #HeadphoneControls { padding: 4px 2px; }
"""
open(p, 'w').write(s)

# At 125 or 150 percent a meter does not fill its last row of pixels. That row has this color, and
# is black without it.
s = open(p).read()
s += f"""
WVuMeterBase {{ background-color: {PANEL}; }}
#LatencyMeter WVuMeterBase {{ background-color: #dcdcdc; }}
"""
open(p, 'w').write(s)

# --- deck: hotcue and loop buttons get narrower on small screens, instead of covering each other
# A strut without height gives a group its normal width. The buttons share what is left of it.
def strut(w, least, extra=''):
    return f'<WidgetGroup><SizePolicy>max,min</SizePolicy><MinimumSize>{least},0</MinimumSize><Layout>horizontal</Layout><Children><WidgetGroup><Size>{w}f,0min</Size></WidgetGroup></Children>{extra}</WidgetGroup>'
def shown(key, negate):
    return f'<Connection><ConfigKey>{key}</ConfigKey>' + ('<Transform><Not/></Transform>' if negate else '') + '<BindProperty>visible</BindProperty></Connection>'
s = open(f'{OUT}/controls/button_hotcue.xml').read()
assert s.count('<MinimumSize>26,26</MinimumSize>') == 2
write('controls/button_hotcue_soft.xml', s.replace('<MinimumSize>26,26</MinimumSize>', '<MinimumSize>22,26</MinimumSize>'))
s = open(f'{OUT}/decks/row_5_transportLoopJump.xml').read()
a = s.index('<WidgetGroup><!-- HotCues -->'); b = s.index('</WidgetGroup><!-- HotCues -->')
cues = s[a:b].replace('button_hotcue.xml', 'button_hotcue_soft.xml')
cues = cues.replace('<Children>', '<Children>' + strut(104, 88, shown('[Skin],show_8_hotcues', False)) + strut(52, 44, shown('[Skin],show_8_hotcues', True)), 1)
s = s[:a] + cues + s[b:]
a = s.index('<ObjectName>LoopControls</ObjectName>'); b = s.index('</WidgetGroup><!-- /Loop buttons + beatloop size spinbox -->')
loops = one(s[a:b], '<MinimumSize>78,52</MinimumSize>', '<MinimumSize>76,52</MinimumSize>').replace('<Children>', '<Children>' + strut(104, 76), 1)
k = loops.rindex('<ObjectName>AlignLeftTop</ObjectName>')
row = one(one(loops[k:], '<ObjectName>AlignLeftTop</ObjectName>', '<ObjectName>LoopButtons</ObjectName>'), '<SizePolicy>min,max</SizePolicy>', '<SizePolicy>me,max</SizePolicy>')
assert row.count('26f,26f') == 4
write('decks/row_5_transportLoopJump.xml', s[:a] + loops[:k] + row.replace('26f,26f', '19me,26f') + s[b:])

# The same for the spinning records.
s = open(p).read()
s += f"""
WSpinnyBase {{ background-color: {PANEL}; }}
"""
open(p, 'w').write(s)

# --- big waveforms: a thin line between two decks while one of them is empty -------------------
# Two groups on top of each other, one for each deck. Empty decks have the highlight 0.
def divider(a, b, four=False):
    def line(deck, inner):
        return f'<WidgetGroup><ObjectName>WaveformDivider</ObjectName><Layout>horizontal</Layout><Size>1me,1f</Size><Children>{inner}</Children><Connection><ConfigKey>[Channel{deck}],track_loaded</ConfigKey><BindProperty>highlight</BindProperty></Connection>' + ('<Connection><ConfigKey persist="true">[Skin],show_4decks</ConfigKey><BindProperty>visible</BindProperty></Connection>' if four else '') + '</WidgetGroup>'
    return line(a, line(b, ''))
s = open(f'{OUT}/waveforms_container.xml').read()
start = '<WidgetGroup>\n                <Layout>horizontal</Layout>\n                <SizePolicy>me,me</SizePolicy>\n                <Children>\n                  <Template src="skin:/waveform.xml">'
assert s.count(start) == 4
parts = s.split(start)
s = parts[0] + start + parts[1] + divider(3, 1, True) + start + parts[2] + divider(1, 2) + start + parts[3] + divider(2, 4, True) + start + parts[4]
write('waveforms_container.xml', s)
s = open(p).read()
s += """
#WaveformDivider { margin: 0px; padding: 0px; border: none; background-color: transparent; }
#WaveformDivider[highlight="0"] { background-color: #cfcfcf; }
"""
open(p, 'w').write(s)

import glob
# --- sharp at 100 percent: labels are text ------------------------------------------------------
# The originals are images of text with an outline. Text snaps to the pixels, images do not.
def last_fill(name):
    return re.findall(r'fill="(#[0-9a-f]+)"', open(f'{OUT}/paper/buttons/{name}.svg').read())[-1]
s = open(p).read()
label = r'btn__(?:[1-8](?:_active|_active_dark)?|cue_deck(?:_active)?|sync_deck(?:_active)?|eq_kill_(?:high|mid|low)(?:_on)?|split(?:_active)?)'
def as_text(m):
    name = m[1].replace('btn__1', 'btn__2')  # The 1 is a path.
    return f'image: none; color: {last_fill(name)};'
s, n = re.subn(rf'image: url\(skin:/paper/buttons/({label})\.svg\) no-repeat center center;', as_text, s); assert n > 30, n
# The arrows of saved loops and jumps stay images. The number in them is text too.
s, n = re.subn(r'(image: url\(skin:/paper/buttons/btn__[1-8]_(?:loop|jump)\w*\.svg\) no-repeat center center;)', rf'\1 color: {INK};', s); assert n >= 16, n
s += f"""
WPushButton#HotcueButton {{ font-size: 13px; font-weight: bold; }}
WPushButton#CueDeck, WPushButton#SyncDeck {{ font-size: 12px; font-weight: bold; }}
WPushButton#SplitCue {{ font-size: 11px; font-weight: bold; }}
#EQKillButton_High, #EQKillButton_Mid, #EQKillButton_Low {{ font-size: 11px; font-weight: bold; }}
/* Windows puts the arrow above the title. */
WTrackTableViewHeader::up-arrow, WTrackTableViewHeader::down-arrow {{
  subcontrol-origin: padding; subcontrol-position: center right; right: 3px; width: 12px; height: 12px; background-color: #efefef; }}
"""
open(p, 'w').write(s)
for f in glob.glob(f'{OUT}/paper/buttons/btn__[1-8]_loop*.svg') + glob.glob(f'{OUT}/paper/buttons/btn__[1-8]_jump*.svg'):
    s = open(f).read()
    s = re.sub(r'<text\b.*?</text>', '', s, flags=re.S)
    s = re.sub(r'<g [^>]*aria-label="1"[^>]*>.*?</g>', '', s, flags=re.S)
    open(f, 'w').write(s)
number = r'(<Number>\d</Number>)'
for f in ('controls/button_hotcue.xml', 'controls/button_hotcue_soft.xml'):
    edit(f, (number, r'\1<Text><Variable name="number"/></Text><Alignment>center</Alignment>'))
for f in ('decks/row_5_transportLoopJump.xml', 'decks/row_5_transportLoopJump_compact.xml'):
    s = open(f'{OUT}/{f}').read()
    a = s.index('<ObjectName>CueDeck</ObjectName>'); b = s.index('</CueButton>', a)
    cue, n = re.subn(r'<Variable name="state_[01]_text"/>', 'CUE', s[a:b]); assert n == 2
    write(f, s[:a] + cue.replace('<Variable name="Align"/>', 'center') + s[b:])
for f in ('decks/rate_controls.xml', 'decks/rate_controls_compact.xml'):
    s = open(f'{OUT}/{f}').read()
    a = s.index('<ObjectName>SyncDeck</ObjectName>'); k = s.index('<NumberStates>2</NumberStates>', a) + len('<NumberStates>2</NumberStates>')
    write(f, s[:k] + ''.join(f'<State><Number>{i}</Number><Text>SYNC</Text><Alignment>center</Alignment></State>' for i in (0, 1)) + s[k:])
s = open(f'{OUT}/mixer/mixer_headphone.xml').read()
a = s.index('<ObjectName>SplitCue</ObjectName>'); b = s.index('</PushButton>', a)
split = re.sub(r'\s*<(Unpressed|Pressed)\b.*?</\1>', '', s[a:b], flags=re.S)
write('mixer/mixer_headphone.xml', s[:a] + re.sub(number, r'\1<Text>SPLIT</Text><Alignment>center</Alignment>', split) + s[b:])
for f in ('mixer/channel_left.xml', 'mixer/channel_right.xml', 'mixer/channel_4decks.xml'):
    edit(f, (r'(<SetVariable name="EqRange">([HML])\w+</SetVariable>)', r'\1<SetVariable name="EqLetter">\2</SetVariable>'))
for f in ('mixer/eq_knob_left.xml', 'mixer/eq_knob_right.xml', 'mixer/eq_knob_4decks.xml'):
    s = open(f'{OUT}/{f}').read()
    a = s.index('<ObjectName>EQKillButton_'); b = s.index('</EffectPushButton>', a)
    write(f, s[:a] + re.sub(number, r'\1<Text><Variable name="EqLetter"/></Text><Alignment>center</Alignment>', s[a:b]) + s[b:])

# --- sharp at 100 percent: icons in their exact size --------------------------------------------
# A button of 26 pixels has room for 22, so an image of 24 was scaled down, off the pixel grid.
def crop(name, x, y):
    f = f'{OUT}/paper/buttons/{name}'; s = open(f).read()
    w, h = (int(v) for v in re.search(r'viewBox="0 0 (\d+) (\d+)"', s).groups())
    s = s.replace(f'viewBox="0 0 {w} {h}"', f'viewBox="{x} {y} {w - 2 * x} {h - 2 * y}"', 1)
    s = re.sub(r'(<svg\b[^>]*?\s)width="\d+"', rf'\g<1>width="{2 * (w - 2 * x)}"', s, count=1)
    s = re.sub(r'(<svg\b[^>]*?\s)height="\d+"', rf'\g<1>height="{2 * (h - 2 * y)}"', s, count=1)
    open(f, 'w').write(s)
for f in sorted(os.listdir(f'{OUT}/paper/buttons')):
    if not f.startswith('btn__'): continue
    box = re.search(r'viewBox="0 0 (\d+) (\d+)"', open(f'{OUT}/paper/buttons/{f}').read())
    size = tuple(int(v) for v in box.groups()) if box else ()
    if size == (24, 24): crop(f, 1, 1)
    elif size in ((20, 24), (18, 24), (50, 24)): crop(f, 0, 1)
    elif f.startswith('btn__key_') and size == (20, 20): crop(f, 1, 1)
# Pause was pale gray, which is hard to see on orange.
for name in ('pause_sampler', 'pause_deck_mini', 'lib_preview_pause'):
    f = f'{OUT}/paper/buttons/btn__{name}.svg'; s = open(f).read(); assert '#cdcdcd' in s
    open(f, 'w').write(s.replace('#cdcdcd', INK))

# --- sharp at 100 percent: the record. Fewer and clearer grooves, a needle without a soft shadow -
def svg(size, box, b): return f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {box} {box}">{b}</svg>'
write('paper/style/spinny_bg.svg', svg(120, 120, '<rect width="120" height="120" fill="#efefef"/><circle cx="60" cy="60" r="56" fill="#dedede" stroke="#b4b4b4" stroke-width="2"/>'
      + ''.join(f'<circle cx="60" cy="60" r="{r}" fill="none" stroke="#cccccc" stroke-width="2"/>' for r in (44, 32)) + '<circle cx="60" cy="60" r="19" fill="#f7f7f7" stroke="#bcbcbc" stroke-width="2"/>'))
for name, c in (('spinny_indicator', '#9a9a9a'), ('spinny_indicator_playing', '#ffffff')):
    write(f'paper/style/{name}.svg', svg(440, 110, f'<rect x="48.6" y="4.5" width="12.8" height="37" rx="6.4" fill="#2b2b2b"/><rect x="51" y="6.9" width="8" height="32.2" rx="4" fill="{c}"/>'))

# --- drag the gap between the decks and the library ---------------------------------------------
# Three panes: waveforms, decks and racks (always their own height), library.
s = open(f'{OUT}/skin.xml').read()
s = one(s, '<SplitSizes>230,600</SplitSizes>', '<SplitSizes>270,210,480</SplitSizes><StretchFactors>0,0,1</StretchFactors>')
s = one(s, '[Skin],stackedWaveforms_splitSize', '[Paper],main_split_sizes')
s = one(s, '<Collapsible>0,0</Collapsible>', '<Collapsible>0,0,0</Collapsible>')
a = s.index('<ObjectName>DecksMixerContainer</ObjectName>'); b = s.index('<SingletonContainer>', a); c = s.index('</SingletonContainer>', b) + len('</SingletonContainer>')
head = one(s[a:b], '<SizePolicy>me,me</SizePolicy>', '<SizePolicy>me,max</SizePolicy>') if s[a:b].count('<SizePolicy>me,me</SizePolicy>') == 1 else s[a:b].replace('<SizePolicy>me,me</SizePolicy>', '<SizePolicy>me,max</SizePolicy>', 1)
s = s[:a] + head + '</Children></WidgetGroup><WidgetGroup><Layout>vertical</Layout><SizePolicy>me,me</SizePolicy><Children>' + s[b:]
write('skin.xml', s)

# --- three text colors --------------------------------------------------------------------------
PRIMARY, SECONDARY, DISABLED = INK, '#585858', '#a2a2a2'
SCHEME = {PRIMARY: '#444444 #262626 #1a1a1a #2c2c2c #252525', SECONDARY: '#666666 #606060 #6c6c6c #696969 #545454 #787878 #8c8c8c', DISABLED: '#c2c2c2 #c4c4c4 #b7b7b7'}
SCHEME = {old: new for new, olds in SCHEME.items() for old in olds.split()}
s = re.sub(r'(?<![-\w])color:\s*(#[0-9a-f]{6})', lambda m: 'color: ' + SCHEME.get(m[1], m[1]), open(p).read())
decks = [f'#{d}{n}' for d in ('Deck', 'DeckCompact', 'DeckMini') for n in range(1, 5)]
s += f"""
/* Primary: what you read. Secondary: labels, and buttons that are off. */
WTrackTableViewHeader, #PreviewLabel, #MainMenu, #MainMenu::item, #MainMenu QMenu, #MainMenu QMenu QCheckBox,
WEffectSelector:!editable, WEffectSelector:!editable:on, WEffectChainPresetSelector:!editable, WEffectChainPresetSelector:!editable:on,
#fadeModeCombobox:!editable, #fadeModeCombobox:!editable:on, WSearchLineEdit QAbstractScrollArea, WEffectSelector QAbstractScrollArea,
WEffectChainPresetSelector QAbstractScrollArea, #fadeModeCombobox QAbstractScrollArea, #SamplerBpm, #SamplerBpmMini {{ color: {PRIMARY}; }}
{', '.join(f'{d} #ArtistText, {d} #ArtistTextSmall' for d in decks)}, #DurationText {{ color: {SECONDARY}; }}
#MainMenu::item:disabled, #MainMenu QMenu::item:disabled, WSearchLineEdit:disabled {{ color: {DISABLED}; }}
"""
open(p, 'w').write(s)
# Icons follow the text.
for f in glob.glob(f'{OUT}/paper/buttons/btn__*.svg'):
    s = open(f).read()
    open(f, 'w').write(re.sub(r'#[0-9a-f]{6}', lambda m: SCHEME.get(m[0], m[0]) if SCHEME.get(m[0]) != DISABLED else m[0], s))

# --- menus and lists ----------------------------------------------------------------------------
# A white card with a shadow. SoftPopups is the width of the shadow, the rest of the border is the round corner.
SHADOW, CORNER = 8, 6
EDGE = SHADOW + CORNER; W = 2 * EDGE + 20
layers = ''.join(f'<rect x="{SHADOW - i}" y="{SHADOW - i + 2}" width="{W - 2 * (SHADOW - i)}" height="{W - 2 * (SHADOW - i) - 1}" rx="{CORNER + i}" fill="#000000" fill-opacity="{0.008 + 0.004 * (6 - i):.3f}"/>' for i in range(6, -1, -1))
write('paper/style/popup.svg', f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{W}" viewBox="0 0 {W} {W}">{layers}'
      f'<rect x="{SHADOW}" y="{SHADOW}" width="{W - 2 * SHADOW}" height="{W - 2 * SHADOW}" rx="{CORNER}" fill="#c6c6c6"/>'
      f'<rect x="{SHADOW + 1}" y="{SHADOW + 1}" width="{W - 2 * SHADOW - 2}" height="{W - 2 * SHADOW - 2}" rx="{CORNER - 1}" fill="{KEY}"/></svg>')
s = open(f'{OUT}/skin.xml').read()
write('skin.xml', one(s, '</manifest>', f'</manifest>\n  <SoftPopups>{SHADOW}</SoftPopups>'))
MENUS = ['#MainMenu QMenu', 'WLibrarySidebar QMenu', 'WTrackTableViewHeader QMenu', 'WLibraryTextBrowser QMenu', 'WTrackMenu', 'WTrackMenu QMenu', 'QLineEdit QMenu', 'QPlainTextEdit QMenu', 'WCoverArtMenu', 'WEffectChainPresetButton QMenu']
LISTS = ['WEffectSelector', 'WEffectChainPresetSelector', 'WSearchLineEdit', '#fadeModeCombobox']
def each(names, *parts): return ', '.join(n + part for n in names for part in parts)
s = open(p).read()
s = s.replace('menu_arrow_white.svg', 'menu_arrow_ivory.svg')
s += f"""
{each(LISTS, ' QComboBoxPrivateContainer')} {{ background-color: transparent; border: none; }}
{each(MENUS, '')}, {each(LISTS, ' QAbstractItemView')} {{
  background-color: transparent; border-width: {EDGE}px; border-radius: 0px; border-image: url(skin:/paper/style/popup.svg) {EDGE} {EDGE} {EDGE} {EDGE} stretch stretch; }}
{each(MENUS, ' WStarRating')} {{ background-color: {KEY}; }}
{each(MENUS, '::item', ' QCheckBox')} {{ background-color: {KEY}; border-radius: 4px; }}
/* A list that scrolls on every system, not a menu. */
{each(LISTS, '')} {{ combobox-popup: 0; }}
{each(LISTS, "::item")} {{ background-color: {KEY}; }}
{each(MENUS, '::item:selected', ' QCheckBox:hover', ' QCheckBox:focus')}, {each(LISTS, '::item:selected')} {{ background-color: {ROW_ON}; color: {PRIMARY}; }}
{each(MENUS, '::separator')} {{ height: 1px; margin: 4px 8px; border: none; background-color: #dcdcdc; }}
QToolTip, WCueMenuPopup {{ background-color: {KEY}; border: 1px solid #c6c6c6; }}
WCueMenuPopup QLabel {{ background-color: {KEY}; }}
"""
open(p, 'w').write(s)

# The longest key name is twice as long as the others.
s = open(f'{OUT}/decks/key_controls.xml').read(); assert s.count('<MinimumSize>30,') >= 1 and s.count('<MaximumSize>65,') >= 1
write('decks/key_controls.xml', s.replace('<MinimumSize>30,', '<MinimumSize>86,').replace('<MaximumSize>65,', '<MaximumSize>96,').replace('<MaximumSize>142,', '<MaximumSize>176,'))
edit('decks/deck_mini.xml', (r'(<ObjectName>KeyTextSmall</ObjectName>.*?<Size>)44min', r'\g<1>84min'))

# The filter knob stays when no filter is selected, so that it can be set before one is.
for side in ('left', 'right', '4decks'):
    edit(f'mixer/quick_effect_knob_{side}.xml', (r'\s*<Connection>\s*<ConfigKey><Variable name="QuickEffectGroup"/>,loaded_chain_preset</ConfigKey>.*?</Connection>', ''))
edit('decks/row_1_keyVinylFx.xml', (r'<MaximumSize>142,', '<MaximumSize>176,'))

# --- the record of a track without a cover -------------------------------------------------------
# Flat shapes, as thin rings look rough in this size. Dark like the covers, so that the needle is plain white.
write('paper/style/spinny_bg.svg', svg(496, 124, '<rect width="124" height="124" fill="#efefef"/><circle cx="62" cy="62" r="60.2" fill="#4a4a4a"/>'
      '<circle cx="62" cy="62" r="44" fill="#424242"/><circle cx="62" cy="62" r="20" fill="#dcdcdc"/><circle cx="62" cy="62" r="3" fill="#4a4a4a"/>'))
masks = glob.glob(f'{OUT}/paper/style/spinny_mask_*.svg'); assert masks
for f in masks:
    write(os.path.relpath(f, OUT), svg(496, 124, '<path fill-rule="evenodd" fill="#efefef" d="M0 0H124V124H0ZM62 1.8A60.2 60.2 0 1 0 62 122.2A60.2 60.2 0 1 0 62 1.8Z"/>'))
for name, c in (('spinny_indicator', '#bdbdbd'), ('spinny_indicator_playing', '#ffffff')):
    write(f'paper/style/{name}.svg', svg(496, 124, f'<rect x="54.5" y="6.5" width="15" height="37" rx="7.5" fill="#000000" fill-opacity="0.35"/><rect x="57" y="9" width="10" height="32" rx="5" fill="{c}"/>'))

# --- crossfader side: larger ----------------------------------------------------------------------
# Twice the size on the screen, so that the edges are on whole pixels.
def side_pill(active):
    glyph = {'L': 'M-3 -5V5H4', '-': 'M-3.5 0H3.5', 'R': 'M-3.5 5V-5H.5A2.9 2.9 0 0 1 .5 .8H-3.5M.3 .8L4 5'}
    b = f'<rect x="1" y="1" width="82" height="30" rx="7" fill="{KEY}" stroke="#bdbdbd" stroke-width="2"/>'
    for i, k in enumerate('L-R'):
        if k == active:
            b += f'<rect x="{i * 28 + 2}" y="2" width="24" height="28" rx="6" fill="{"#d6d6d6" if k == "-" else PRESSED}"/>'
        b += f'<path transform="translate({i * 28 + 14} 16) scale(1.25)" d="{glyph[k]}" fill="none" stroke="{PRIMARY if k == active else SECONDARY}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
    return SVG.format(w=84, h=32, b=b)
for side, k in (('left', 'L'), ('mid', '-'), ('right', 'R')):
    for kind in ('default', 'warning'):
        write(f'paper/buttons/btn__xfader_deck_{side}_{kind}.svg', side_pill(k))
s = open(f'{OUT}/controls/button_xfader_deck.xml').read()
assert s.count('<Size>33f,15f</Size>') == 2 and s.count('<Size>11f,15f</Size>') == 3
write('controls/button_xfader_deck.xml', s.replace('<Size>33f,15f</Size>', '<Size>42f,16f</Size>').replace('<Size>11f,15f</Size>', '<Size>14f,16f</Size>'))
