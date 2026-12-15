import sys
from PIL import Image, ImageDraw

from pretty import pretty

# box drawing chars -> directions (dx, dy)
N, E, S, W = (0, -1), (1, 0), (0, 1), (-1, 0)
DIRS = {'┌': (S, E), '┐': (S, W), '└': (N, E), '┘': (N, W), '│': (N, S), '─': (E, W)}
CELL = 8

BG_COLOR, BROKEN_COLOR, OPEN_TILE, FOUND_TILE = 'black', (60, 60, 60), (220, 0, 0), (200, 200, 200)


def render(lines: list[str], filename: str):
    """Draws the grid lines (raw or pretty chars) as png into filename."""
    # raw chars ('F', '-', '#', ...) become box drawing chars, pretty ones stay as they are
    grid = [pretty(line) for line in lines]
    h, w = len(grid), max(len(line) for line in grid)
    img = Image.new('RGB', (w * CELL, h * CELL), BG_COLOR)
    draw = ImageDraw.Draw(img)
    half = CELL // 2
    for y, line in enumerate(grid):
        for x, c in enumerate(line):
            x0, y0 = x * CELL, y * CELL
            if c == '▓':
                draw.rectangle([x0, y0, x0 + CELL - 1, y0 + CELL - 1], fill=BROKEN_COLOR)
            elif c == '·':
                draw.rectangle([x0 + half - 1, y0 + half - 1, x0 + half, y0 + half], fill=OPEN_TILE)
            elif c in DIRS:
                cx, cy = x0 + half, y0 + half
                for dx, dy in DIRS[c]:
                    # rectangle instead of line: width=2 lines shift by one pixel depending on direction
                    ex, ey = cx + dx * half, cy + dy * half
                    draw.rectangle([min(cx, ex) - 1, min(cy, ey) - 1, max(cx, ex), max(cy, ey)], fill=FOUND_TILE)
    img.save(filename)


if __name__ == '__main__':
    # usage: python render.py output.png [input.txt]     (without an input file: reads stdin)
    with open(sys.argv[2]) if len(sys.argv) > 2 else sys.stdin as f:
        render([line.rstrip('\n') for line in f if line.strip()], sys.argv[1])
