"""Restyle the versioned Cannes OSM map for CrossRun's website.

Uses the existing OpenStreetMap geometry and Valhalla pedestrian examples.
No live map service, synthetic geography, or personal activity is used.
Render the resulting SVG to 1400px WebP for the website.
"""
import json
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

assets = Path(__file__).resolve().parents[1] / 'assets'
old = ET.parse(assets / 'cannes-real-focus.svg').getroot()
routes = json.loads((assets / 'cannes-routes.json').read_text())
common = routes['common']
a, b = common[0], common[-1]
paul, laura = routes['paul'], routes['laura']
i, j, k = paul.index(a), paul.index(b), laura.index(b)
assert paul[i:j+1] == common == laura[:k+1]
assert routes['metrics']['common_m'] == 1000

def mercator(point):
    lon, lat = map(math.radians, point)
    return lon, math.asinh(math.tan(lat))

x0, y0 = mercator((6.974, 43.543))
x1, y1 = mercator((7.004, 43.564))
scale = min(1000/(x1-x0), 930/(y1-y0))

def xy(point):
    x, y = mercator(point)
    return (500+(x-(x0+x1)/2)*scale, 465-(y-(y0+y1)/2)*scale)

def route(points):
    return 'M'+'L'.join(f'{x:.1f},{y:.1f}' for x, y in map(xy, points))

def node(point, stroke):
    x, y = xy(point)
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="#162844" stroke="{stroke}" stroke-width="4"/>'

svg = ['''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="850" viewBox="0 25 1000 850">
<title>Deux parcours, un kilomètre en commun à Cannes</title>
<desc>Exemple cartographique à Cannes-La Bocca, avec le tronçon commun en jaune. Données © contributeurs OpenStreetMap, itinéraires d’exemple calculés avec Valhalla.</desc>
<defs><linearGradient id="sea" x1="0" x2="1" y1="0" y2="1" gradientUnits="objectBoundingBox"><stop stop-color="#214c72"/><stop offset="1" stop-color="#111e39"/></linearGradient></defs>
<rect width="1000" height="930" fill="url(#sea)"/>
<g stroke-linecap="round" stroke-linejoin="round">''']
fills = {'#f5f5ef':'#253b56', '#dcead4':'#213f4b', '#e5eddc':'#28465a',
         '#eee6cc':'#526176', '#c7e9f2':'#234960', '#b9e1ec':'#234960'}
for path in old[1].findall('{*}path'):
    d, fill, stroke = path.get('d'), path.get('fill'), path.get('stroke')
    if not d or stroke == '#5b6b7f':
        continue
    if fill in fills:
        svg.append(f'<path d="{d}" fill="{fills[fill]}"/>')
    elif stroke in ('#fff', '#b9cab1', '#94c8d5'):
        width = float(path.get('stroke-width'))
        if stroke == '#94c8d5':
            color, width = '#6687a3', 1.6
        elif stroke == '#b9cab1':
            color, width = '#435e69', max(1, width * .8)
        elif width > 4:
            color, width = '#61768e', width * .66
        else:
            color, width = '#435873', max(1.05, width * .78)
        svg.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width:.2f}"/>')

blue, coral, lime = '#78a7ff', '#ffa18d', '#e1fa53'
for points, color, width in [(paul[:i+1],coral,8), (paul[j:],coral,8),
                              (laura[k:],blue,8), (common,lime,11)]:
    d = route(points)
    svg.append(f'<path d="{d}" fill="none" stroke="#111e35" stroke-width="{width+7}"/>')
    svg.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"/>')

svg += [node(a,lime), node(b,lime)]
mx,my = xy(common[len(common)//2])
svg += [f'''<path d="M{mx:.1f} {my:.1f}v50l24 24h48" fill="none" stroke="{lime}" stroke-width="2.5"/>
<circle cx="{mx:.1f}" cy="{my:.1f}" r="5" fill="#172944" stroke="{lime}" stroke-width="2"/>
<g font-family="Inter, Arial, sans-serif">
<rect x="36" y="52" width="266" height="45" rx="5" fill="#172944" stroke="#516985"/>
<path d="m51 85 10-20h6L57 85zm10 0 10-20h6L67 85z" fill="{lime}"/>
<text x="89" y="81" font-size="17" font-weight="700" letter-spacing="2.1" fill="#ecf1fa">CROSSRUN / ATLAS</text>
<text x="945" y="72" text-anchor="middle" fill="#e7eefb" font-weight="700" font-size="19">N</text>
<path d="m945 82 10 24-10-6-10 6z" fill="#e7eefb"/>
<text x="406" y="115" fill="#c2d6d9" font-size="21" font-weight="700" letter-spacing="2">CROIX DES GARDES</text>
<text x="42" y="545" fill="#c3d2e5" font-size="19" font-weight="700" letter-spacing="1.8">LA BOCCA</text>
<text x="641" y="600" fill="#9eb4d2" font-size="18" font-weight="700" letter-spacing="1.2">BD DU MIDI</text>
<rect x="{mx+72:.1f}" y="{my+43:.1f}" width="300" height="62" rx="8" fill="#101c35" stroke="{lime}" stroke-width="2"/>
<text x="{mx+93:.1f}" y="{my+82:.1f}" fill="{lime}" font-size="28" font-weight="800">1 km</text>
<text x="{mx+168:.1f}" y="{my+81:.1f}" fill="#f3f6fb" font-size="22" font-weight="700">en commun</text>
<text x="38" y="839" fill="#f4f7ff" font-size="29" font-weight="800" letter-spacing="2">BAIE DE CANNES</text>
<path d="M840 824v10h119v-10" fill="none" stroke="#bfd3ed" stroke-width="2"/>
<text x="959" y="816" text-anchor="end" fill="#bfd3ed" font-size="18" font-weight="700">300 m</text>
</g></g></svg>''']
Path(sys.argv[1]).write_text(''.join(svg), encoding='utf-8')
