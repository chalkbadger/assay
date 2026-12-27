#!/usr/bin/env python3
"""Make each badge's SVG from its JSON, and the "Use this badge" box on its assay page.

Run from the repository root whenever a file in badges/ changes, including after a rerun:

    python3 scripts/badges.py          # write badges/ASSAY-*.svg and the page boxes
    python3 scripts/badges.py --check  # fail when an SVG or a box is missing or out of date

Needs only Python 3. badges/ASSAY-*.json (read by shields.io) is the source; everything
this writes is made from it, so the two forms of a badge always say the same thing.
The SVG uses no external fonts, images or scripts, and is served by Assay itself, so a
README can show it without shields.io.

--check also checks each assay's claim family (RULES.md#claim-families): the
"**Claim family:**" line under the page's title, the badge JSON's "family" field, the
Family column on CHALKBOARD.md and the family's list there must all name the same family.
"""
import json, re, sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://assay.chalkbadger.com'
START, END = '<!-- use-this-badge: made by scripts/badges.py -->', '<!-- /use-this-badge -->'

# shields.io's named colours, so a badge can use either a name or a hex value.
NAMED = {
    'brightgreen': '4c1', 'green': '97ca00', 'yellowgreen': 'a4a61d', 'yellow': 'dfb317',
    'orange': 'fe7d37', 'red': 'e05d44', 'blue': '007ec6', 'grey': '555', 'gray': '555',
    'lightgrey': '9f9f9f', 'lightgray': '9f9f9f', 'success': '4c1', 'important': 'fe7d37',
    'critical': 'e05d44', 'informational': '007ec6', 'inactive': '9f9f9f',
}

# Character widths in tenths of a pixel at 11px (DejaVu Sans, close to Verdana). The SVG
# also sets textLength, so the text fits its box in whatever sans-serif font the reader has.
CHARS = ' !"#$%&\'()*+,-./0123456789:;<=>?@ABCDEFGHIJKLMNOPQRSTUVWXYZ[\\]^_`abcdefghijklmnopqrstuvwxyz{|}~·–—’“”…'
WIDTHS = [35, 44, 51, 92, 70, 105, 86, 30, 43, 43, 55, 92, 35, 40, 35, 37, 70, 70, 70, 70, 70, 70, 70, 70,
          70, 70, 37, 37, 92, 92, 92, 58, 110, 75, 75, 77, 85, 70, 63, 85, 83, 32, 32, 72, 61, 95, 82, 87,
          66, 87, 76, 70, 67, 81, 75, 109, 75, 67, 75, 43, 37, 43, 92, 55, 55, 67, 70, 60, 70, 68, 39, 70,
          70, 31, 31, 64, 31, 107, 70, 67, 70, 70, 45, 57, 43, 70, 65, 90, 65, 65, 58, 70, 37, 70, 92, 35,
          55, 110, 35, 57, 57, 110]
WIDTH = dict(zip(CHARS, WIDTHS))

# The chalkbadger badger (assets/chalkbadger.png, the GitHub avatar) traced with potrace,
# one colour, drawn 14px wide.
LOGO = (
    'M615 3269 c-27 -5 -133 -20 -235 -33 -125 -17 -217 -35 -283 -56 l-97 -31 0 -1574 0 -1575 979 0 '
    '979 0 -28 83 c-109 315 -147 577 -121 847 16 158 83 363 146 446 14 18 34 58 46 89 12 32 29 65 38 '
    '74 9 9 24 28 33 43 139 213 652 253 1435 112 153 -28 175 -27 261 12 29 13 56 24 60 24 71 0 147 '
    '219 88 254 -10 6 -32 21 -50 33 -17 13 -44 31 -60 40 -43 27 -146 122 -286 263 -132 133 -227 223 '
    '-350 330 -99 87 -149 139 -167 175 -90 176 -346 238 -484 119 -29 -26 -191 1 -394 66 -255 81 -393 '
    '121 -480 140 -49 10 -137 30 -195 43 -58 14 -134 28 -170 32 -36 3 -132 15 -215 26 -178 24 -380 32 '
    '-450 18z m590 -275 c55 -9 143 -22 196 -29 53 -8 129 -23 170 -35 41 -11 112 -30 159 -41 47 -12 '
    '132 -37 190 -56 58 -19 134 -43 170 -53 64 -18 397 -131 435 -149 11 -5 72 -26 135 -46 63 -20 120 '
    '-40 125 -45 6 -4 24 -10 40 -14 50 -12 275 -127 385 -197 96 -60 138 -89 172 -114 22 -16 55 -39 73 '
    '-50 28 -18 65 -45 200 -146 22 -16 68 -50 103 -75 72 -51 80 -65 58 -98 -60 -92 -238 -85 -521 20 '
    '-49 18 -103 36 -120 40 -16 4 -77 24 -135 44 -58 21 -181 63 -275 94 -246 81 -485 164 -520 180 -16 '
    '8 -57 22 -89 31 -33 10 -87 30 -120 45 -34 15 -79 33 -101 40 -22 7 -122 53 -222 102 -100 48 -185 '
    '88 -188 88 -2 0 -42 18 -89 40 -46 22 -88 40 -92 40 -5 0 -47 18 -94 39 -198 91 -554 207 -687 224 '
    '-180 24 -70 68 347 141 38 6 182 -4 295 -20z m1605 -132 c40 -19 87 -85 97 -133 8 -42 -10 -32 -36 '
    '20 -52 101 -165 113 -298 31 -43 -26 -42 -14 4 39 55 64 154 83 233 43z M3046 2247 c-35 -35 -33 '
    '-62 8 -103 76 -76 193 10 123 91 -34 40 -97 46 -131 12z '
)


def colour(value):
    value = str(value).strip().lower().lstrip('#')
    value = NAMED.get(value, value)
    if not re.fullmatch(r'[0-9a-f]{3}|[0-9a-f]{6}', value):
        raise ValueError(f'unknown colour {value!r}')
    return '#' + value


def width(text):
    """Text width in tenths of a pixel."""
    return sum(WIDTH.get(c, 110) for c in text)


def svg(label, message, color):
    label_w, message_w = width(label), width(message)
    left = 50 + 140 + 40 + label_w + 60    # padding, logo, gap, text, padding (tenths)
    right = 60 + message_w + 60
    total = left + right
    title = escape(f'{label}: {message}', {'"': '&quot;'})
    label_x, message_x = 230 + label_w // 2, left + right // 2
    texts = []
    for x, w, t in ((label_x, label_w, escape(label)), (message_x, message_w, escape(message))):
        texts.append(f'<text x="{x}" y="150" fill="#010101" fill-opacity=".3" transform="scale(.1)" textLength="{w}">{t}</text>')
        texts.append(f'<text x="{x}" y="140" transform="scale(.1)" fill="#fff" textLength="{w}">{t}</text>')
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{total / 10:g}" height="20" role="img" aria-label="{title}">'
        f'<title>{title}</title>'
        f'<linearGradient id="s" x2="0" y2="100%"><stop offset="0" stop-color="#bbb" stop-opacity=".1"/><stop offset="1" stop-opacity=".1"/></linearGradient>'
        f'<clipPath id="r"><rect width="{total / 10:g}" height="20" rx="3" fill="#fff"/></clipPath>'
        f'<g clip-path="url(#r)"><rect width="{left / 10:g}" height="20" fill="#555"/>'
        f'<rect x="{left / 10:g}" width="{right / 10:g}" height="20" fill="{color}"/>'
        f'<rect width="{total / 10:g}" height="20" fill="url(#s)"/></g>'
        f'<path fill="#fff" transform="translate(5 4.15) scale(.03553) translate(0 328) scale(.1 -.1)" d="{LOGO}"/>'
        f'<g fill="#fff" text-anchor="middle" font-family="Verdana,Geneva,DejaVu Sans,sans-serif" text-rendering="geometricPrecision" font-size="110">'
        + ''.join(texts) + '</g></svg>\n'
    )


def snippet(alt, image, link):
    alt = re.sub(r'([\\\[\]])', r'\\\1', alt)
    return f'[![{alt}]({image})]({link})'


def box(assay_id, alt):
    page = f'{SITE}/assays/{assay_id}/'
    return '\n'.join([
        START,
        '<div class="cb-use-badge" markdown="1">',
        '',
        '**Use this badge**',
        '',
        snippet(alt, f'../../badges/{assay_id}.svg', page),
        '',
        'Served by Assay itself, so it works without shields.io:',
        '',
        '```markdown',
        snippet(alt, f'{SITE}/badges/{assay_id}.svg', page),
        '```',
        '',
        'Or through shields.io:',
        '',
        '```markdown',
        snippet(alt, f'https://img.shields.io/endpoint?url={SITE}/badges/{assay_id}.json', page),
        '```',
        '',
        '</div>',
        END,
    ])


FAMILY_LINE = re.compile(r'\*\*Claim family:\*\* \[([^\]]+)\]\(\.\./\.\./CHALKBOARD\.md#([a-z0-9-]+)\)')


def slug(name):
    """The heading anchor GitHub and Jekyll give a family's heading on CHALKBOARD.md."""
    return re.sub(r'[^a-z0-9 -]', '', name.lower()).replace(' ', '-')


def family_problems():
    """Each assay's family, named the same on its page, badge JSON and the Chalkboard."""
    problems = []
    board = (ROOT / 'CHALKBOARD.md').read_text()
    column, listed, heading = {}, {}, None
    for line in board.splitlines():
        if line.startswith('### '):
            heading = line[4:].strip()
        elif line.startswith('| [ASSAY-'):
            cells = [c.strip() for c in line.strip('|').split(' | ')]
            m = re.fullmatch(r'\[([^\]]+)\]\(#([a-z0-9-]+)\)', cells[3])
            column[cells[0][1:cells[0].index(']')]] = m and m.group(1)
            if m and m.group(2) != slug(m.group(1)):
                problems.append(f'CHALKBOARD.md: {cells[0]} links its family to #{m.group(2)}, not #{slug(m.group(1))}')
        elif heading and line.startswith('- [ASSAY-'):
            listed.setdefault(line[3:line.index(']')], []).append(heading)
    for page in sorted((ROOT / 'assays').glob('ASSAY-*/index.md')):
        assay_id, where = page.parent.name, page.relative_to(ROOT)
        lines = page.read_text().splitlines()
        m = FAMILY_LINE.fullmatch(lines[2]) if len(lines) > 2 else None
        if not m:
            problems.append(f'{where}: line 3 must be "**Claim family:** [<family>](../../CHALKBOARD.md#<anchor>)"')
            continue
        family = m.group(1)
        if m.group(2) != slug(family):
            problems.append(f'{where}: family link should end #{slug(family)}')
        badge = ROOT / 'badges' / f'{assay_id}.json'
        if badge.exists():
            got = json.loads(badge.read_text()).get('family')
            if got != family:
                problems.append(f'{badge.relative_to(ROOT)}: "family" is {got!r}; the page says {family!r}')
        if column.get(assay_id) != family:
            problems.append(f'CHALKBOARD.md: {assay_id} Family column is {column.get(assay_id)!r}; the page says {family!r}')
        if listed.get(assay_id) != [family]:
            problems.append(f'CHALKBOARD.md: {assay_id} should be listed once, under "### {family}" in Claim families')
    return problems


def expected():
    """Every file this script makes, with its content."""
    out, problems = {}, []
    badges = sorted((ROOT / 'badges').glob('ASSAY-*.json'))
    for badge in badges:
        assay_id = badge.stem
        try:
            b = json.loads(badge.read_text())
            label, message = str(b['label']), str(b['message'])
            out[badge.with_suffix('.svg')] = svg(label, message, colour(b['color']))
        except (ValueError, KeyError, TypeError) as e:
            problems.append(f'{badge.relative_to(ROOT)}: {e}')
            continue
        page = ROOT / 'assays' / assay_id / 'index.md'
        if not page.exists():
            problems.append(f'{badge.relative_to(ROOT)}: no assay page at {page.relative_to(ROOT)}')
        else:
            text = page.read_text()
            new = box(assay_id, f'{label} · {message}')
            pattern = re.compile(re.escape(START) + r'.*?' + re.escape(END), re.S)
            if not pattern.search(text):
                problems.append(f'{page.relative_to(ROOT)}: no "Use this badge" box; add the two marker lines from scripts/badges.py where it belongs')
            else:
                out[page] = pattern.sub(lambda m: new, text, count=1)
    with_badge = {b.stem for b in badges}
    for page in sorted((ROOT / 'assays').glob('ASSAY-*/index.md')):
        if page.parent.name not in with_badge and START in page.read_text():
            problems.append(f'{page.relative_to(ROOT)}: "Use this badge" box but no badge JSON; remove the box')
    problems += family_problems()
    for orphan in sorted((ROOT / 'badges').glob('ASSAY-*.svg')):
        if orphan.with_suffix('.json') not in badges:
            problems.append(f'{orphan.relative_to(ROOT)}: no matching JSON; delete it with its badge')
    return out, problems


def main():
    check = '--check' in sys.argv[1:]
    out, problems = expected()
    for path, content in out.items():
        current = path.read_text() if path.exists() else None
        if current == content:
            continue
        if check:
            state = 'missing' if current is None else 'out of date'
            problems.append(f'{path.relative_to(ROOT)}: {state}; run python3 scripts/badges.py')
        else:
            path.write_text(content)
            print(f'wrote {path.relative_to(ROOT)}')
    for p in problems:
        print(p, file=sys.stderr)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
