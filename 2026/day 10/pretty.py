import sys

# block characters (unicode), only for looking at the grid
BOX_CHARS = {
    '#': '█', '.': ' ',
}

DIR_CHARS = {
    (0, -1): '↑', (1, 0): '→', (0, 1): '↓', (-1, 0): '←'
}

CHARDIR_CHARS = {
    'U': '↑', 'R': '→', 'D': '↓', 'L': '←'
}

def pretty_path(path: list) -> str:
    return list(map(lambda char: DIR_CHARS[char], path))

def chardir2path(charpath: str) -> str:
    return ''.join([CHARDIR_CHARS[c] for c in charpath])

def pretty(line: str) -> str:
    return ''.join(BOX_CHARS.get(c, c) for c in line)


# wall chars by their wall neighbors (north, east, south, west)
WALL_CHARS = {
    (False, False, False, False): '■',
    (True, False, False, False): '╵', (False, True, False, False): '╶',
    (False, False, True, False): '╷', (False, False, False, True): '╴',
    (True, False, True, False): '│', (False, True, False, True): '─',
    (True, True, False, False): '└', (False, True, True, False): '┌',
    (False, False, True, True): '┐', (True, False, False, True): '┘',
    (True, True, True, False): '├', (True, False, True, True): '┤',
    (False, True, True, True): '┬', (True, True, False, True): '┴',
    (True, True, True, True): '┼',
}


def is_wall(block, x, y) -> bool:
    return 0 <= y < len(block) and 0 <= x < len(block[y]) and block[y][x] == '#'


def wall_char(block, x, y) -> str:
    neighbors = (is_wall(block, x, y - 1), is_wall(block, x + 1, y),
                 is_wall(block, x, y + 1), is_wall(block, x - 1, y))
    return WALL_CHARS[neighbors]


def pretty_block(block, highlights=set(), highhighlights=set()) -> str:
    """block is a list of rows (strings or lists of chars), walls get real corners"""
    lines = []
    for y, row in enumerate(block):
        line = ''
        for x, c in enumerate(row):
            p = tuple([x, y])
            if c == '#':
                line += wall_char(block, x, y)
            elif p in highhighlights:
                line += 'X'
            elif p in highlights:
                line += 'o'
            else:
                line += BOX_CHARS.get(c, c)
        lines.append(line)
    return '\n'.join(lines)


if __name__ == '__main__':
    # usage: python pretty.py [input.txt]     (without a file: reads stdin)
    with open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin as f:
        # blocks are separated by blank lines
        for block in f.read().split('\n\n'):
            print(pretty_block(block.strip('\n').split('\n')))
            print()
