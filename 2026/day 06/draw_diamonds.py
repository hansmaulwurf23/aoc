# Grosses Gitter mit den Lichtern 1, 2, 3 und je zwei auf der Spitze stehenden Quadraten
# (alle Punkte mit Manhattan-Abstand d zum jeweiligen Licht). y waechst nach unten.
#   durchgezogen + gefuellt: Abstand zu Licht 2026
#   gestrichelt:             Abstand zum Mittelpunkt (Teil 1)
import sys
from PIL import Image, ImageDraw, ImageFont

POINTS = {1: ((47, 30), 27, 23, (214, 39, 40)),     # Koordinate, Abstand zu 2026, Abstand zur Mitte, Farbe
          2: ((29, 59), 20, 24, (31, 119, 180)),
          3: ((56, 35), 31, 27, (44, 160, 44))}
W, H = 90, 85          # Gitter von 0..W x 0..H
STEP = 12              # Pixel pro Gittereinheit
MARGIN = 60
DASH = 8               # Laenge von Strich und Luecke in Pixeln

img = Image.new('RGB', (2 * MARGIN + W * STEP, 2 * MARGIN + H * STEP + 70), 'white')
d = ImageDraw.Draw(img, 'RGBA')
font = ImageFont.truetype('DejaVuSans.ttf', 14)
font_b = ImageFont.truetype('DejaVuSans-Bold.ttf', 18)

def px(x, y):
    return MARGIN + x * STEP, MARGIN + y * STEP


def diamond(x, y, dist):
    return [px(x + dist, y), px(x, y + dist), px(x - dist, y), px(x, y - dist)]


def dashed_line(p, q, col, width):
    (x1, y1), (x2, y2) = p, q
    length = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
    steps = int(length // DASH)
    for i in range(0, steps, 2):
        a, b = i / steps, min(i + 1, steps) / steps
        d.line([(x1 + (x2 - x1) * a, y1 + (y2 - y1) * a),
                (x1 + (x2 - x1) * b, y1 + (y2 - y1) * b)], fill=col, width=width)


# Gitterlinien, jede 10. kraeftiger und beschriftet
for x in range(W + 1):
    c = (170, 170, 170) if x % 10 == 0 else (232, 232, 232)
    d.line([px(x, 0), px(x, H)], fill=c, width=1)
    if x % 10 == 0:
        d.text((px(x, 0)[0], MARGIN - 12), str(x), font=font, fill='black', anchor='ms')
for y in range(H + 1):
    c = (170, 170, 170) if y % 10 == 0 else (232, 232, 232)
    d.line([px(0, y), px(W, y)], fill=c, width=1)
    if y % 10 == 0:
        d.text((MARGIN - 10, px(0, y)[1]), str(y), font=font, fill='black', anchor='rm')

# Rauten zu 2026: gefuellt und durchgezogen
for nr, ((x, y), dist_2026, dist_center, col) in POINTS.items():
    corners = diamond(x, y, dist_2026)
    d.polygon(corners, fill=col + (28,))
    d.line(corners + corners[:1], fill=col, width=3)

# Rauten zur Mitte: gestrichelt
for nr, ((x, y), dist_2026, dist_center, col) in POINTS.items():
    corners = diamond(x, y, dist_center)
    for p, q in zip(corners, corners[1:] + corners[:1]):
        dashed_line(p, q, col, 3)

# Mittelpunkte der Lichter
for nr, ((x, y), dist_2026, dist_center, col) in POINTS.items():
    cx, cy = px(x, y)
    d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=col)
    d.text((cx + 9, cy - 9), f'{nr}', font=font_b, fill=col, anchor='lb')

# Legende
ly = MARGIN + H * STEP + 30
lx = MARGIN
for nr, ((x, y), dist_2026, dist_center, col) in POINTS.items():
    d.rectangle([lx, ly - 8, lx + 16, ly + 8], fill=col)
    d.text((lx + 24, ly), f'Licht {nr} bei ({x},{y})', font=font, fill='black', anchor='lm')
    d.text((lx + 24, ly + 22), f'zu 2026: {dist_2026}, zur Mitte: {dist_center}', font=font, fill='black', anchor='lm')
    lx += 300
d.line([(MARGIN, ly + 50), (MARGIN + 30, ly + 50)], fill='black', width=3)
d.text((MARGIN + 38, ly + 50), 'Abstand zu 2026', font=font, fill='black', anchor='lm')
dashed_line((MARGIN + 300, ly + 50), (MARGIN + 330, ly + 50), 'black', 3)
d.text((MARGIN + 338, ly + 50), 'Abstand zur Mitte', font=font, fill='black', anchor='lm')

img.save(sys.argv[1] if len(sys.argv) > 1 else 'diamonds.png')
