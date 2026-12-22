#!/usr/bin/env python3
"""Make the link-preview cards (1200x630 PNG) and their descriptions.

Run from the repository root after adding or changing an assay:

    python3 scripts/cards.py

Needs Python 3 and Pillow (pip install pillow). Runs scripts/badges.py first, then writes:
- assets/cards/default.png: the card for every page without its own.
- assets/cards/ASSAY-*.png: one per assay, from badges/ASSAY-*.json (claim, tool and
  version, green for Enforced, blue for Guarded) and the assay page's bold lead sentence.
- _data/cards.yml: each assay page's description and card, read by _layouts/default.html.
"""
import json, random, re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

import badges  # scripts/badges.py

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / 'assets' / 'fonts'
W, H = 1200, 630
SLATE, CHALK, CHALK_DIM, GOLD = (43, 49, 51), (241, 238, 230), (210, 206, 196), (242, 215, 133)
KINDS = {'2ea44f': ('Enforced', (46, 164, 79)), '007ec6': ('Guarded', (0, 126, 198))}
DEFAULT_TAGLINE = 'Independent tests of what agent safety tools claim'


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def wrap(draw, text, face, width):
    lines, line = [], ''
    for word in text.split():
        trial = (line + ' ' + word).strip()
        if draw.textlength(trial, font=face) <= width or not line:
            line = trial
        else:
            lines.append(line)
            line = word
    return lines + [line]


def board():
    """The slate chalkboard with a faint chalk dust, the same every run."""
    img = Image.new('RGB', (W, H), SLATE)
    dust = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(dust)
    rng = random.Random(7)
    for _ in range(9000):
        x, y = rng.randrange(W), rng.randrange(H)
        d.point((x, y), fill=(255, 255, 255, rng.randrange(6, 22)))
    for cx, cy, r in ((260, 150, 420), (980, 520, 360)):
        for i in range(r, 0, -12):
            d.ellipse((cx - i, cy - i * 0.7, cx + i, cy + i * 0.7), fill=(255, 255, 255, 1))
    img.paste(dust, (0, 0), dust)
    return img


def brand(img, label='chalkbadger'):
    """The badger logo in chalk white, then the wordmark."""
    logo = Image.open(ROOT / 'assets' / 'chalkbadger.png').convert('RGBA')
    logo = logo.resize((64, int(64 * logo.height / logo.width)))
    # The logo is dark on light: its darkness (inside its own alpha) becomes the chalk mask.
    dark = logo.convert('L').point(lambda v: 255 - v)
    alpha = Image.composite(dark, Image.new('L', logo.size, 0), logo.getchannel('A'))
    white = Image.new('RGBA', logo.size, CHALK + (255,))
    white.putalpha(alpha)
    img.paste(white, (72, 60), white)
    ImageDraw.Draw(img).text((150, 62), label, font=font('bricolage-grotesque-700.woff2', 44), fill=CHALK)


def chalk_underline(draw, x0, x1, y):
    """A rough, hand-drawn underline in gold."""
    rng = random.Random(int(x0 + x1))
    pts = [(x, y + rng.uniform(-2.5, 2.5)) for x in range(int(x0), int(x1), 18)] + [(x1, y)]
    draw.line(pts, fill=GOLD, width=6, joint='curve')
    draw.line([(px, py + 5) for px, py in pts[1:-1]], fill=GOLD + (120,), width=2)


def default_card(tagline, footer, out):
    img = board()
    brand(img)
    draw = ImageDraw.Draw(img, 'RGBA')
    face = font('bricolage-grotesque-700.woff2', 76)
    lines = wrap(draw, tagline, face, W - 144)
    y = 210
    for line in lines:
        draw.text((72, y), line, font=face, fill=CHALK)
        y += 88
    last = lines[-1]
    chalk_underline(draw, 72, 72 + draw.textlength(last, font=face), y + 4)
    draw.text((72, H - 82), footer, font=font('atkinson-hyperlegible-700.woff2', 30), fill=CHALK_DIM)
    img.save(out, optimize=True)


def assay_card(assay_id, claim, tool, kind, out):
    name, colour = kind
    img = board()
    brand(img)
    draw = ImageDraw.Draw(img, 'RGBA')
    draw.rectangle((0, 0, 14, H), fill=colour)
    pill = font('atkinson-hyperlegible-700.woff2', 30)
    pw = draw.textlength(name, font=pill) + 44
    draw.rounded_rectangle((72, 178, 72 + pw, 230), radius=26, fill=colour)
    draw.text((94, 186), name, font=pill, fill=(255, 255, 255))
    face = font('bricolage-grotesque-700.woff2', 68)
    y = 262
    for line in wrap(draw, claim[0].upper() + claim[1:], face, W - 144)[:3]:
        draw.text((72, y), line, font=face, fill=CHALK)
        y += 80
    body = font('atkinson-hyperlegible-700.woff2', 34)
    draw.text((72, y + 16), tool, font=body, fill=CHALK_DIM)
    draw.text((72, H - 82), assay_id + '  assay.chalkbadger.com', font=font('atkinson-hyperlegible-400.woff2', 28), fill=CHALK_DIM)
    img.save(out, optimize=True)


def lead_sentence(page):
    """The assay page's bold lead sentence, as plain text."""
    for line in page.read_text().splitlines():
        m = re.match(r'^\*\*(.+?)\*\*\s*$', line.strip())
        if m:
            text = re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', m.group(1))
            return re.sub(r'[`*]', '', text)
    return ''


def main():
    if badges.main():  # the badge SVGs and page boxes first, from the same JSON
        raise SystemExit(1)
    cards = ROOT / 'assets' / 'cards'
    cards.mkdir(parents=True, exist_ok=True)
    default_card(DEFAULT_TAGLINE, 'assay.chalkbadger.com', cards / 'default.png')
    data = []
    for badge in sorted((ROOT / 'badges').glob('ASSAY-*.json')):
        assay_id = badge.stem
        page = ROOT / 'assays' / assay_id / 'index.md'
        if not page.exists():
            continue
        b = json.loads(badge.read_text())
        parts = b['message'].split(' · ')
        kind = KINDS.get(b['color'].lower(), ('Not current', (120, 128, 126)))
        assay_card(assay_id, parts[0], parts[1] if len(parts) > 1 else '', kind, cards / (assay_id + '.png'))
        data.append((f'/assays/{assay_id}/', lead_sentence(page), f'/assets/cards/{assay_id}.png'))
    with open(ROOT / '_data' / 'cards.yml', 'w') as f:
        f.write('# Made by scripts/cards.py. Each assay page: its description and link-preview card.\n')
        for url, description, image in data:
            f.write(f'{json.dumps(url)}:\n  description: {json.dumps(description, ensure_ascii=False)}\n  image: {json.dumps(image)}\n')


if __name__ == '__main__':
    main()
