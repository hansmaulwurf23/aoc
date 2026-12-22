import datetime
from collections import deque

from aopython import tuple_add

begin_time = datetime.datetime.now()

def bfs_to_gate(start):
    q = deque([start, 0])
    seen = set()
    result = []

    while q:
        cur, steps = q.popleft()
        x, y = cur

        # found a gate?
        if y == 0 or y == len(grid) or (y == len(grid) // 2 and x == len(grid[0])):
            result.add(cur)

        for d in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nxt = tuple_add(cur, d)
            if in_grid(nxt, block) and nxt not in seen and _tile(nxt, block) != WALL:
                q.append((nxt, steps + 1, path + [d]))
                seen.add(nxt)

    return result


def build_distance_matrix(mundane):
    '''
    build distance matrix, by starting every block on the left edge in the center and finding the other gates (U, R, D)
    '''
    distances = dict()
    for name, block in mundane.items():
        print(name, block)


def read_file(file_path):
    recursive, mundane = dict(), dict()
    with open('./code00.txt') as f:
        blocks = f.read().split('\n\n\n')

    for block in blocks:
        name, rec, mun = block.split('\n\n')
        name = name[len('Room "'):][0]
        recursive[name] = rec.split('\n')
        mundane[name] = mun.split('\n')

    # last block holds an empty line
    mundane[name].pop(-1)
    return recursive, mundane

recursive, mundane = read_file('./code00.txt')
build_distance_matrix(mundane)
print(datetime.datetime.now() - begin_time)
