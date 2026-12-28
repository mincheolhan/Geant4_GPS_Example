#!/usr/bin/env python3
"""Write index.html and ex1.html to ex38.html from the macros and the plots.

    python3 tools/build_site.py      (run in the site folder)
"""
import os
import re
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)

# From macros/README of exgps, spelling corrected. test32 is a surface source
# in the macro, although the README calls it a volume source.
DESC = dict(enumerate('''Point source, isotropic radiation, monoenergetic
Square plane source, cosine-law radiation, linear energy
Rectangular plane source, isotropic radiation, power-law energy
Circular plane source, cosine-law radiation, exponential energy
Elliptical plane source, isotropic radiation, bremsstrahlung energy
Spherical surface source, isotropic radiation, black-body energy
Cylindrical surface source, cosine-law radiation, cosmic diffuse energy
Ellipsoidal surface source, isotropic radiation, linear energy
Parallelepiped surface source, isotropic radiation, linear energy
Spherical volume source, isotropic radiation, linear energy
Cylindrical volume source, isotropic radiation, power-law energy
Ellipsoidal volume source, isotropic radiation, power-law energy
Parallelepiped volume source, cosine-law radiation, exponential energy
Rotated circular plane source, isotropic radiation, exponential energy
Rotated cylindrical surface source, isotropic radiation, bremsstrahlung energy
Rotated parallelepiped volume source, isotropic radiation, bremsstrahlung energy
Confined spherical volume source, isotropic radiation, exponential energy
Square plane source, cosine-law radiation, user-defined energy histogram
Square plane source, cosine-law radiation, point-wise energy spectrum with linear interpolation
Square plane source, cosine-law radiation, point-wise energy spectrum with logarithmic interpolation
Square plane source, cosine-law radiation, point-wise energy spectrum with exponential interpolation
Square plane source, cosine-law radiation, point-wise energy spectrum with spline interpolation
Square plane source with x and y biasing, user-defined theta and phi, user-defined energy per nucleon
Spherical volume source with z biasing, isotropic radiation with theta and phi biasing, integral point-wise energy spectrum
Spherical volume source, isotropic radiation with theta and phi biasing, user-defined momentum histogram
Square plane source, cosine-law radiation with theta and phi limits, linear energy with biasing
Square plane source, user-defined theta, point-wise momentum spectrum with linear interpolation
Ion source (He-3), square plane, isotropic radiation, monoenergetic
Annular plane source, cosine-law radiation, exponential energy
Rotated 1D beam, Gaussian beam energy
Two beams with relative intensities
Spherical surface source with biased position, isotropic radiation with theta and phi biasing
Beam focused on a point
Two sources fired in the same event
Biased sampling of a power-law spectrum
Biased sampling of a point-wise spectrum
Biased sampling of an exponential spectrum
Point-wise energy spectrum read from the file spectrum.dat'''.split('\n'), 1))

GROUPS = [
    ('Point and plane sources', 1, 5),
    ('Surface sources', 6, 9),
    ('Volume sources', 10, 13),
    ('Rotated and confined sources', 14, 17),
    ('User-defined energy spectra', 18, 22),
    ('Biasing and user-defined distributions', 23, 27),
    ('Ions, beams and combined sources', 28, 34),
    ('Biased and file-based spectra', 35, 38),
]

PLOTS = [
    ('bias', 'Energy spectrum, unbiased and biased'),
    ('h11', 'Energy spectrum'),
    ('h21', 'Position, x-y'),
    ('h22', 'Position, y-z'),
    ('h23', 'Position, z-x'),
    ('h24', 'Direction, cos θ against φ'),
    ('h25', 'Direction, θ against φ'),
    ('h13', 'Direction, cos θ'),
    ('h14', 'Direction, φ'),
    ('h12', 'Vertex density against distance from the origin'),
]

# Short notes for the reader, HTML.
NOTE = {
    17: 'The source volume is a sphere, but <code>/gps/pos/confine</code> keeps only the vertices inside the '
        'physical volume <code>Sphere_phys</code>, so the source is the overlap of two spheres.',
    21: 'No particles come out between 7 and 10 MeV. Exponential interpolation cannot handle two neighbouring points '
        'with the same value, so Geant4 prints a “Flat line segment” warning and gives that segment zero intensity.',
    23: 'The energy axis runs to 50 MeV here. The macro stops at 15 MeV, but an alpha particle (4 nucleons) reaches '
        '40 MeV with this spectrum.',
    24: 'The plots count particles as they were sampled. The weights that undo the biasing are not applied.',
    25: 'The plots count particles as they were sampled. The weights that undo the biasing are not applied.',
    26: 'The plots count particles as they were sampled. The weights that undo the biasing are not applied.',
    31: 'The two peaks are the 400 MeV proton beam and the 600 MeV electron beam, with intensities 5 and 10. '
        'The θ axis is widened to 0–180° so that both beams are visible.',
    32: 'The plots count particles as they were sampled. The weights that undo the biasing are not applied. '
        'The θ axis is widened to 0–180°.',
    34: 'Each event has two primaries, one from each source, so the plots hold 200,000 entries. Some axes are wider '
        'than in the macro, because the gamma source at z = 10 cm sits exactly on the edge of its range.',
    35: 'The macro runs twice. The second run samples energies from a 1/E spectrum and gives each particle a weight. '
        'With the weights applied it agrees with the first run and also covers the high-energy tail.',
    36: 'The macro runs twice. The second run samples energies from a 1/E spectrum and gives each particle a weight. '
        'With the weights applied it agrees with the first run.',
    37: 'The macro runs twice. The second run samples energies from a 1/E spectrum and gives each particle a weight. '
        'With the weights applied it agrees with the first run.',
    38: 'No particles come out between 7 and 10 MeV. Exponential interpolation cannot handle two neighbouring points '
        'with the same value, so Geant4 prints a “Flat line segment” warning and gives that segment zero intensity.',
}

# Macros that do not work as shipped in 11.5.0: (problem, what the fixed macro does)
BROKEN = {
    23: ('With Geant4 11.5.0 this macro hangs at the first event, because the energy-per-nucleon '
         '(<code>Epn</code>) code locks the same mutex twice.',
         'The plots come from a version that gives the same histogram as total energy: '
         '<code>/gps/ene/type User</code>, with every energy multiplied by 4, the number of nucleons in an alpha.'),
    27: ('With Geant4 11.5.0 this macro stops with “particle not defined”. The momentum spectrum '
         '(<code>/gps/ene/emspec 0</code>) is converted before the particle type is known.',
         'The plots come from a version whose points are already converted from momentum to kinetic energy.'),
    36: ('With Geant4 11.5.0 the second run of this macro gives no valid energies (NaN), because the energy limits are '
         'not set for a point-wise spectrum.',
         'The plots come from a version that adds <code>/gps/ene/min</code> and <code>/gps/ene/max</code> before '
         '<code>/gps/ene/biasAlpha</code>.'),
}

ENERGY = dict(Lin='Linear', Pow='Power law', Exp='Exponential', Brem='Bremsstrahlung', Bbody='Black body',
              Cdg='Cosmic diffuse gamma', User='User histogram', Arb='Point-wise', Epn='Energy per nucleon',
              Gauss='Gaussian')
ANGLE = dict(iso='Isotropic', cos='Cosine law', user='User histogram', beam1d='1D beam', beam2d='2D beam',
             focused='Focused')
SHAPE = dict(Para='Parallelepiped')


def read(path):
    with open(path, encoding='utf-8') as f:
        return f.read().replace('\r', '')


def split_macro(text):
    """GPS part of a macro, and the GPS commands given after the first run."""
    text = text.split('/run/initialize\n', 1)[1]
    first, rest = re.split(r'^#\s*commands below are independent of gps.*\n', text, maxsplit=1, flags=re.M)
    trim = lambda s: re.sub(r'\A(?:#?[ \t]*\n)+|(?:\n#?[ \t]*)+\Z', '', s)
    return trim(first), '\n'.join(re.findall(r'^/gps/.*$', rest, re.M))


def facts(text):
    """Particle, position, direction and energy of each source."""
    out = []
    for src in re.split(r'^/gps/source/add .*$', text, flags=re.M):
        def get(cmd):
            m = re.findall(r'^/gps/%s[ \t]+(.+?)[ \t]*$' % cmd, src, re.M)
            return m[-1] if m else ''
        shape = get('pos/shape')
        shape = SHAPE.get(shape, shape)
        kind = get('pos/type') or 'Point'
        ene = get('ene/type')
        out.append([
            ('Particle', 'He-3 ion' if get('particle') == 'ion' else get('particle')),
            ('Position', kind + (', ' + shape.lower() if shape else '')),
            ('Direction', ANGLE.get(get('ang/type'), 'Fixed, ' + get('direction'))),
            ('Energy', ENERGY[ene] if ene in ENERGY else 'Mono, ' + get('energy')),
        ])
    return out


def colour(text):
    rows = []
    for line in text.split('\n'):
        if line.startswith('#'):
            rows.append('<i>%s</i>' % escape(line))
        elif line.startswith('/'):
            cmd, _, arg = line.partition(' ')
            arg, mark, com = arg.partition('#')
            rows.append('<b>%s</b> %s%s' % (escape(cmd), escape(arg), '<i>%s</i>' % escape(mark + com) if mark else ''))
        else:
            rows.append(escape(line))
    return '\n'.join(rows)


def page(title, body, desc, current=0):
    nav = []
    for g, a, b in GROUPS:
        nav.append('<h2>%s</h2><ul>' % g)
        for i in range(a, b + 1):
            cur = ' aria-current="page"' if i == current else ''
            nav.append('<li><a href="ex%d.html"%s><span>test%02d</span> %s</a></li>' % (i, cur, i, escape(DESC[i])))
        nav.append('</ul>')
    side = '' if not current else '<details id="side"><summary>All examples</summary><nav>%s</nav></details>' % ''.join(nav)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600&amp;family=JetBrains+Mono:wght@400;600&amp;family=Outfit:wght@600&amp;display=swap">
<link rel="stylesheet" href="style.css">
</head>
<body class="{'example' if current else 'home'}">
{side}{body}
<script src="site.js"></script>
</body>
</html>
'''


FOOT = '''<footer><p>Macros from the Geant4 11.5.0 example <code>examples/extended/eventgenerator/exgps</code>. This product
includes software developed by Members of the Geant4 Collaboration
(<a href="https://cern.ch/geant4">cern.ch/geant4</a>), see the <a href="LICENSE-Geant4.txt">Geant4 Software License</a>.</p></footer>'''


def example(n):
    name = 'test%02d' % n
    text = read('macros/%s.mac' % name)
    first, later = split_macro(text)
    srcs = facts(first)
    rows = []
    for i, s in enumerate(srcs):
        label = '<h3>Source %d</h3>' % (i + 1) if len(srcs) > 1 else ''
        rows.append(label + '<dl>' + ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (k, escape(v)) for k, v in s) + '</dl>')
    code = '<div class="code"><button type="button" class="copy">Copy</button><pre>%s</pre></div>' % colour(first)
    if later:
        code += '<h3>Before the second run</h3><div class="code"><pre>%s</pre></div>' % colour(later)
    links = '<a href="macros/%s.mac" download>Download %s.mac</a>' % (name, name)
    if '/gps/hist/file' in first:
        links += ' <a href="macros/spectrum.dat" download>spectrum.dat</a>'
    warn = ''
    if n in BROKEN:
        warn = ('<aside><h2>Does not run as shipped</h2><p>%s</p><p>%s</p>'
                '<p><a href="macros/%s_fixed.mac" download>Download %s_fixed.mac</a></p></aside>'
                % (*BROKEN[n], name, name))
    figs = []
    for key, cap in PLOTS:
        f = 'plots/%s_%s.png' % (name, key)
        if os.path.exists(f):
            figs.append('<figure%s><a href="%s"><img src="%s" alt="%s, %s" width="1000" height="760"%s></a>'
                        '<figcaption>%s</figcaption></figure>'
                        % (' class="wide"' if key == 'bias' else '', f, f, name, escape(cap),
                           ' loading="lazy"' if len(figs) > 3 else '', escape(cap)))
    note = '<p class="note">%s</p>' % NOTE[n] if n in NOTE else ''
    prev = '<a href="ex%d.html">Previous: test%02d</a>' % (n - 1, n - 1) if n > 1 else '<span></span>'
    nxt = '<a href="ex%d.html">Next: test%02d</a>' % (n + 1, n + 1) if n < 38 else '<span></span>'
    body = f'''<div id="page">
<header><p><a href="index.html">Geant4 General Particle Source examples</a></p>
<h1>{name}: {escape(DESC[n][0].lower() + DESC[n][1:] if not DESC[n].startswith('Ion') else 'ion' + DESC[n][3:])}</h1>
{''.join(rows)}</header>
<main>
{warn}<div class="cols"><section class="macro"><h2>GPS commands</h2>{code}
<p class="links">{links}</p>
<details class="full"><summary>Full macro</summary><div class="code"><pre>{colour(text.rstrip())}</pre></div></details></section>
<section class="plots"><h2>Resulting distribution plots</h2>{note}<div class="grid">{''.join(figs)}</div></section></div>
<p class="step">{prev}{nxt}</p>
</main>
{FOOT}</div>'''
    return page('%s: GPS example' % name, body, DESC[n], n)


def index():
    cards = []
    for g, a, b in GROUPS:
        items = ''.join(
            '<li><a href="ex%d.html"><img src="img/thumb%02d.png" alt="" width="400" height="260" loading="lazy">'
            '<h3>test%02d</h3><p>%s</p></a></li>' % (i, i, i, escape(DESC[i])) for i in range(a, b + 1))
        cards.append('<section><h2>%s</h2><ul class="cards">%s</ul></section>' % (g, items))
    hero = ''.join('<a href="ex%d.html">%s<br>test%02d</a>' % (n, t, n) for n, t in (
        (29, 'Annular plane'), (15, 'Rotated cylinder surface'), (17, 'Confined sphere'), (6, 'Sphere surface')))
    body = f'''<header><div class="in"><h1>Geant4 General Particle Source examples</h1>
<p>38 macros for the GPS, each with the distributions it produces in Geant4 11.5.0.</p>
<div class="hero"><img src="img/sources.png" alt="Starting points of 100,000 particles for four source shapes" width="1240" height="340">
<div>{hero}</div></div></div></header>
<main class="in">
<p class="find"><label for="q">Find an example</label><input id="q" type="search" placeholder="cylinder, beam, bias, power-law" autocomplete="off"><output for="q" id="count"></output></p>
{''.join(cards)}
<section class="about"><h2>How the plots were made</h2>
<p>Every macro ran in the <code>exgps</code> example of Geant4 11.5.0 with 100,000 events, and ROOT drew the histograms.
The macros turn on only some of the histograms. For these pages the energy, position and direction plots were turned on for all
of them. This does not change the source.</p>
<p>To run one yourself, build <code>exgps</code>, then:</p>
<div class="code"><pre>./exgps macros/test01.mac</pre></div>
<p>test23, test27 and test36 do not work as shipped in 11.5.0. Their pages explain why and offer a version that runs.</p></section>
</main>
{FOOT}'''
    return page('Geant4 GPS examples', body, 'Macros and resulting distributions of the 38 Geant4 exgps examples')


for n in range(1, 39):
    with open('ex%d.html' % n, 'w', encoding='utf-8') as f:
        f.write(example(n))
with open('index.html', 'w', encoding='utf-8') as f:
    f.write(index())
print('39 pages written')
