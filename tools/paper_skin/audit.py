"""Lists the Mixxx controls that LateNight exposes and the Paper skin does not."""
import re, sys, glob, os
from xml.etree import ElementTree as ET
RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'res', 'skins')
def keys(start, roots):
    """Expands templates from skin.xml and returns every control key with its variables filled in."""
    out = set()
    def path(src):
        src = src.strip()
        if src.startswith('skins:'): return os.path.join(RES, src[6:].lstrip('/')) if os.path.exists(os.path.join(RES, src[6:].lstrip('/'))) else os.path.join(roots, src[6:].lstrip('/'))
        if src.startswith('skin:'): return os.path.join(os.path.dirname(start), src[5:].lstrip('/'))
        return os.path.join(os.path.dirname(start), src.split(':',1)[-1].lstrip('/'))
    def text(e, v):
        s = e.text or ''
        for c in e:
            if c.tag == 'Variable': s += v.get(c.get('name'), '')
            s += c.tail or ''
        return s.strip()
    def walk(e, v, depth=0):
        for c in e:
            if not isinstance(c.tag, str): continue
            if c.tag == 'SetVariable': v[c.get('name')] = text(c, v)
            elif c.tag == 'Template':
                nv = dict(v); walk_vars(c, nv)
                p = path(re.sub(r'<.*?>','',c.get('src','')))
                if os.path.exists(p) and depth < 40: walk(ET.parse(p).getroot(), nv, depth+1)
                else: out.add('MISSING ' + p) if c.get('src') else walk(c, nv, depth)
            else:
                t = text(c, v)
                if c.tag == 'ConfigKey' or re.match(r'^\[.+\],\S+$', t): out.add(t)
                if c.tag == 'HotcueButton': out.add(f"{text(c.find('Group'), v)},hotcue_{text(c.find('Hotcue'), v)}_activate")
                if c.tag in ('CoverArt','Spinny','StarRating','EffectSelector','EffectChainPresetSelector','EffectChainPresetButton','BeatSpinBox','Battery','RecordingDuration','RateRange','Time','SearchBox','Library','EffectParameterKnobComposed','EffectButtonParameterName'): out.add('widget ' + c.tag)
                walk(c, dict(v) if c.tag in ('WidgetGroup','Children') else v, depth)
    def walk_vars(c, nv):
        for s in c:
            if s.tag == 'SetVariable': nv[s.get('name')] = text(s, nv)
    root = ET.parse(start).getroot(); v = {}
    sch = root.find('.//Schemes/Scheme')
    if sch is not None: walk_vars(sch, v)
    for a in root.iter('attribute'): pass
    walk(root, v); return out
late = keys(f'{RES}/LateNight/skin.xml', RES); ours = keys(f'{RES}/Paper/skin.xml', RES)
norm = lambda s: {re.sub(r'\[Channel[1-4]\]', '[ChannelN]', re.sub(r'Sampler\d+', 'SamplerN', re.sub(r'EffectUnit\d', 'EffectUnitN', re.sub(r'Effect\d\]', 'EffectN]', re.sub(r'(Microphone|Auxiliary)\d*', r'\1N', k))))) for k in s if ',' in k or k.startswith('widget')}
L, P = norm(late), norm(ours)
# A pair of left and right meters covers a mono meter.
for key in ('vu_meter', 'peak_indicator'):
    P |= {k[:-5] for k in P if k.endswith(f',{key}_left') and k[:-4] + 'right' in P}
miss = sorted(k for k in L - P if '[LateNight]' not in k and '[Paper]' not in k)
print(f'LateNight {len(L)} kinds of control, Paper {len(P)}, missing {len(miss)}')
if '-v' in sys.argv: print('\n'.join(miss))
sys.exit(1 if miss else 0)
