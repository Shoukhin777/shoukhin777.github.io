#!/usr/bin/env python3
"""Builds the pages of No Place Like 127.0.0.1 from tools.txt. Usage: python source/build.py   (Python 3.10 or later)"""
import json, html
from pathlib import Path
HERE = Path(__file__).resolve().parent; O = HERE.parent
def read():
    """tools.txt: '# room', '## shelf', then 'repo|name|line'. A leading + stands for 'unlimitedbd-'."""
    T, seen, room = {}, set(), None
    for l in (HERE / 'tools.txt').read_text(encoding='utf-8').splitlines():
        if l.startswith('## '): T[room].append({'name': l[3:], 'tools': []})
        elif l.startswith('# '): room = l[2:]; T[room] = []
        elif l:
            slug, title, line = l.split('|'); slug = 'unlimitedbd-' + slug[1:] if slug[0] == '+' else slug
            if slug in seen: raise SystemExit('listed twice: ' + slug)
            seen.add(slug); T[room][-1]['tools'].append({'slug': slug, 'title': title, 'line': line})
    return T
def av(name, media=''): m = f'media="{media}" ' if media else ''; return f'<source {m}type="image/avif" srcset="/assets/{name}.avif">' if (O / f'assets/{name}.avif').exists() else ''
def pic(name, rest): return f'<picture>{av(name)}<img src="/assets/{name}.webp" {rest}></picture>'
PH, SQ = '(max-aspect-ratio:8/10)', '(max-aspect-ratio:14/10)'
HOMEPIC = f'<picture>{av("poster-phone", PH)}<source media="{PH}" srcset="/assets/poster-phone.webp">{av("poster-square", SQ)}<source media="{SQ}" srcset="/assets/poster-square.webp">{av("poster")}<img src="/assets/poster.webp" alt=""></picture>'
T = read(); E = html.escape; GH = 'https://github.com/Shoukhin777/'
R = {'mac': ('Hackintosh', 'Turn a normal PC into a Mac, from the first look at the parts to the last update.'), 'buildings': ('Buildings', 'Plans, models and sunlight, checked before anyone builds.'), 'video': ('Video', 'Make it, check it, then let it out of the house.'), 'heat': ('Heat and power', 'Stay cool, and stay on when the mains goes off.'),
     'ai': ('Local AI', 'Models and assistants that work on your own machine.'), 'servers': ('Servers', 'Keep the machines running and the backups honest.'), 'network': ('Network', 'Speed, addresses and everything on the wire.'),
     'door': ('Front door', 'Who gets in, and with which key.'), 'roof': ('Rooftop workshop', 'Parts for building tools of your own.')}
K = list(R); n = {k: sum(len(s['tools']) for s in T[k]) for k in K}; ALL = sum(n.values())
ART = {'plan-sheet-maker': 'plan', 'ifc-model-compare': 'ifc', 'room-heat-check': 'heat', 'last-machine-standing': 'last', 'sqlite-two-way-sync': 'sync', 'mcp-receipt-proxy': 'receipt', 'hackintosh-guide': 'mac'}
ALT = {'plan': 'A model of a floor plan standing on its drawing sheet', 'ifc': 'Two model houses, the second with its changed parts in orange', 'heat': 'Five tubes filled to different heights', 'last': 'Four computers lying down and one still standing', 'sync': 'Two stacks of disks joined by cables', 'receipt': 'A small printer with a paper receipt', 'mac': 'An open PC on a desk next to a screen that installs a system'}
def tool(t):
    art = ART.get(t['slug'].replace('unlimitedbd-', '')); url = GH + t['slug']
    im = pic(art, f'alt="{ALT.get(art, "")}" loading="lazy" width="960" height="630"') if art else ''
    return f'<li class="tool{" big" if art else ""}">{im}<div><h3><a href="{url}">{E(t["title"])}</a></h3><p>{E(t["line"])}</p><button type="button" data-copy="git clone {url}.git" aria-label="Copy the clone command for {E(t["title"])}">Copy clone command</button></div></li>'
def page(key, title, desc, main, cls=''):
    path = '/' if key == 'home' else f'/{key}/'; pins = ''.join(f'<a href="/{k}/" data-go data-room="{k}"><b>{R[k][0]}</b> <span>{n[k]}</span></a>' for k in K)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="https://shoukhin777.github.io{path}">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:type" content="website"><meta property="og:url" content="https://shoukhin777.github.io{path}"><meta property="og:image" content="https://shoukhin777.github.io/assets/share.jpg"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#59623F">
<link rel="icon" href="/assets/icon-64.png" sizes="64x64"><link rel="apple-touch-icon" href="/assets/icon.png">
<link rel="preload" href="/assets/stencil.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/style.css">
<link rel="preload" href="/assets/house.glb" as="fetch" crossorigin>
<link rel="preload" href="/assets/house-sky.avif" as="image" type="image/avif" crossorigin>
<link rel="preload" href="/assets/house-night.avif" as="image" type="image/avif" crossorigin>
<link rel="preload" href="/assets/house-bounce.avif" as="image" type="image/avif" crossorigin>
<script type="module" src="/assets/app.js"></script>
</head>
<body data-room="{key}" class="{cls}">
<a class="skip" href="#main">Skip to the tools</a>
<header><a class="mark" href="/" data-go>No Place Like 127.0.0.1</a><nav><button type="button" id="open-find">Find a tool</button><a href="https://github.com/Shoukhin777">GitHub</a></nav></header>
<div id="stage" aria-hidden="true">{HOMEPIC if key == 'home' else pic(f'poster-{key}', 'alt=""')}<canvas></canvas></div>
<nav id="pins" aria-label="Rooms">{pins}</nav>
{main}
<dialog id="find" aria-label="Find a tool"><form method="dialog"><label for="q">Find a tool</label><div><input id="q" type="text" inputmode="search" enterkeyhint="search" autocomplete="off" placeholder="backup, caption, router"><button>Close</button></div></form><p id="count" role="status"></p><div id="hits"></div></dialog>
</body>
</html>
'''
def foot(): return '<footer><p>No Place Like 127.0.0.1 is the home of UnlimitedBD Labs. Built by Shoukhin. The tools are free and open source under the MIT license.</p><p>The light in the model follows the real sun of 21 December, calculated with <a href="https://github.com/Shoukhin777/unlimitedbd-sun-shade-study">Sun and Shade Study</a>.</p><p><a href="https://github.com/Shoukhin777">Shoukhin777 on GitHub</a></p></footer>'
def home():
    six = ['unlimitedbd-plan-sheet-maker', 'unlimitedbd-ifc-model-compare', 'unlimitedbd-room-heat-check', 'unlimitedbd-last-machine-standing', 'unlimitedbd-sqlite-two-way-sync', 'unlimitedbd-mcp-receipt-proxy']; idx = {t['slug']: t for k in K for s in T[k] for t in s['tools']}
    still = {k: pic('still-' + k, f'data-loop="/assets/loop-{k}" alt="" loading="lazy" width="960" height="390"') for k in K}
    rooms = ''.join(f'<li><a href="/{k}/" data-go>{still[k]}<span><b>{R[k][0]}</b><i>{n[k]} tools</i></span></a></li>' for k in K)
    m = f'''<main id="main">
<section class="hero"><h1 tabindex="-1">No Place Like 127.0.0.1</h1><p>{ALL} small tools for a house and all that runs in it. Pick a room.</p>
<div class="clock solid"><label for="time">Move the sun</label><input id="time" type="range" min="360" max="1260" step="1" value="720"><output id="clock" for="time">12:00</output></div></section>
<div class="solid body"><section><h2>Nine rooms</h2><ul class="rooms">{rooms}</ul></section>
<section id="six"><h2>Six to try first</h2><ul class="tools six">{''.join(tool(idx[s]) for s in six)}</ul></section>{foot()}</div>
</main>'''
    return page('home', 'No Place Like 127.0.0.1: small tools by Shoukhin', f'{ALL} small, free, open source tools for a house and all that runs in it: buildings, video, heat, local AI, servers, networks and a complete Hackintosh guide.', m)
def band(k, j): return pic(f's-{k}-{j}', 'alt="" loading="lazy" width="1600" height="420"')
def room(k):
    i = K.index(k); a, b = K[i - 1], K[(i + 1) % len(K)]
    sh = ''.join(f'<section id="s{j}"><div class="band">{band(k, j)}<h2>{E(s["name"])}</h2></div><ul class="tools">{"".join(tool(t) for t in sorted(s["tools"], key=lambda t: t["slug"].replace("unlimitedbd-", "") not in ART))}</ul></section>' for j, s in enumerate(T[k]))
    nav = ''.join(f'<li><a href="#s{j}">{E(s["name"])}</a></li>' for j, s in enumerate(T[k])) if len(T[k]) > 1 else ''
    m = f'''<main id="main">
<section class="hero"><p class="back"><a href="/" data-go>Back to the house</a></p><h1 tabindex="-1">{R[k][0]}</h1><p>{R[k][1]}</p><p class="n">{n[k]} tools</p></section>
<div class="solid body">{f'<nav class="shelves" aria-label="Shelves"><ul>{nav}</ul></nav>' if nav else ''}{sh}
<nav class="next" aria-label="Other rooms"><a href="/{a}/" data-go><span>Room before</span><b>{R[a][0]}</b></a><a href="/{b}/" data-go><span>Next room</span><b>{R[b][0]}</b></a></nav>{foot()}</div>
</main>'''
    return page(k, f'{R[k][0]}: {n[k]} tools in No Place Like 127.0.0.1', f'{R[k][1]} {n[k]} free, open source tools by Shoukhin.', m, 'room')
(O / 'index.html').write_text(home(), encoding='utf-8', newline='\n')
for k in K: (O / k).mkdir(exist_ok=True); (O / k / 'index.html').write_text(room(k))
(O / '404.html').write_text(page('home', 'Page not found', 'This page does not exist.', '<main id="main"><section class="hero"><h1 tabindex="-1">Wrong door</h1><p>There is no page at this address. <a href="/">Go back to the house</a> and pick a room.</p></section></main>'))
(O / '.nojekyll').write_text('\n'); (O / 'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: https://shoukhin777.github.io/sitemap.xml\n')
(O / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>https://shoukhin777.github.io/{p}</loc></url>\n' for p in ['', *[k + '/' for k in K]]) + '</urlset>\n')
json.dump([{'title': t['title'], 'line': t['line'], 'room': R[k][0], 'url': GH + t['slug'], 'find': ' '.join((t['title'], t['line'], t['slug'].replace('-', ' '), R[k][0], s['name'])).lower()} for k in K for s in T[k] for t in s['tools']], open(O / 'assets/tools.json', 'w'), separators=(',', ':'))
print('pages', 1 + len(K), 'tools', ALL)
