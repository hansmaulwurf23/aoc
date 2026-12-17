import datetime
import math
from collections import deque
from pretty import pretty_block, pretty_path
from aopython import tuple_add

begin_time = datetime.datetime.now()
FREE, WALL, ROBOT, SHELTER = '.', '#', '@', 'S'
NORTH, EAST, SOUTH, WEST = [(0, -1), (1, 0), (0, 1), (-1, 0)]
DIRS = (NORTH, EAST, SOUTH, WEST)

def in_grid(p, block):
    """
    returns if p (x, y) is in the given block (list of rows)
    """
    return 0 <= p[0] < len(block[0]) and 0 <= p[1] < len(block)

def _tile(p, block):
    return block[p[1]][p[0]]


def bfs(start, shelters, block):
    q = deque()
    q.append((start, 0, []))
    seen = set()

    while q:
        cur, steps, path = q.popleft()

        if cur in shelters:
            return steps, path, cur

        for d in DIRS:
            nxt = tuple_add(cur, d)
            if in_grid(nxt, block) and nxt not in seen and _tile(nxt, block) in (FREE, SHELTER):
                q.append((nxt, steps + 1, path + [d]))
                seen.add(nxt)


def broadcast_bfs(robot2shelter: dict, block):
    print(robot2shelter)


def min_instr(block):
    robots, shelters = set(), set()
    for x, y, c in [(x, y, c) for y, line in enumerate(block) for x, c in enumerate(line)]:
        if c == ROBOT:   robots.add((x, y))
        if c == SHELTER: shelters.add((x, y))

    min_steps = 0
    robot2shelter = dict()
    for robot in robots:
        steps, path, shelter = bfs(robot, shelters, block)
        robot2shelter[robot] = shelter
        print(pretty_path(path), steps, robot, shelter)
        min_steps += steps

    print(pretty_block(block))
    return min_steps, robot2shelter


blocks = [[]]
with open('./input.txt') as f:
    for l in map(lambda l: l.strip(), f.readlines()):
        if l:
            blocks[-1].append(l)
        else:
            # print(pretty_block(blocks[-1]))
            blocks.append([])

part1 = 1
robot2shelters = []
for block in blocks:
    min_steps, robot2shelter = min_instr(block)
    part1 *= min_steps
    robot2shelters.append(robot2shelter)

print(part1)
assert part1 in [31473598464, 48384]

for block, robot2shelter in zip(blocks, robot2shelters):
    broadcast_bfs(robot2shelter, block)
print(datetime.datetime.now() - begin_time)
