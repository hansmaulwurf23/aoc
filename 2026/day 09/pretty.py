import sys

# box drawing characters (unicode), only for looking at the grid
BOX_CHARS = {
    'F': '┌', '7': '┐', 'L': '└', 'J': '┘',
    '|': '│', '-': '─',
    '#': '▓', '.': '·',
}


def pretty(line: str) -> str:
    return ''.join(BOX_CHARS.get(c, c) for c in line)


if __name__ == '__main__':
    # usage: python pretty.py [input.txt]     (without a file: reads stdin)
    with open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin as f:
        for line in f:
            print(pretty(line.rstrip('\n')))
