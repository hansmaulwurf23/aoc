import datetime
import heapq
import sys
from collections import deque
from functools import reduce
from pretty import pretty_block, pretty_path, DIR_CHARS, chardir2path
from aopython import tuple_add, set_max_memory_usage, vector

set_max_memory_usage(12)
sys.setrecursionlimit(100000)
begin_time = datetime.datetime.now()
FREE, WALL, ROBOT, SHELTER = '.', '#', '@', 'S'
NORTH, EAST, SOUTH, WEST = [(0, -1), (1, 0), (0, 1), (-1, 0)]
DIRS = (NORTH, EAST, SOUTH, WEST)
INVDIRS = {NORTH:SOUTH, SOUTH:NORTH, EAST:WEST, WEST:EAST}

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
            if in_grid(nxt, block) and nxt not in seen and _tile(nxt, block) != WALL:
                q.append((nxt, steps + 1, path + [d]))
                seen.add(nxt)

    return None, None, cur


def join_sets(seen):
    return reduce(lambda x, y: x | y, seen, set())

def soft_move(robot, dir, block):
    newpos = tuple_add(robot, dir)
    if in_grid(newpos, block) and _tile(newpos, block) in (FREE, SHELTER, ROBOT):
        return newpos
    else:
        return robot

def broadcast_bfs(robot2shelter: dict, block):
    robots, shelters = [], []
    for robot, shelter in robot2shelter.items():
        robots.append(robot)
        shelters.append(shelter)

    robots, shelters = tuple(robots), tuple(shelters)

    q = deque(shelters)
    distances_to_shelters = {shelter: 0 for shelter in shelters}
    while q:
        pos = q.popleft()
        for nxt in (tuple_add(pos, d) for d in DIRS):
            if in_grid(nxt, block) and _tile(nxt, block) != WALL and nxt not in distances_to_shelters:
                q.append(nxt)
                distances_to_shelters[nxt] = distances_to_shelters[pos] + 1


    q = [(0, 0, robots)]
    seen = {robots: 0}
    while q:
        lowerbound, steps, robots = heapq.heappop(q)
        steps *= -1

        if robots == shelters:
            return steps

        for d in DIRS:
            nxt = tuple(soft_move(robot, d, block) for robot in robots)
            nxt_steps = steps + 1

            if nxt not in seen or seen[nxt] > nxt_steps:
                max_rest_distance = max(distances_to_shelters[robot] for robot in nxt)
                heapq.heappush(q, (nxt_steps + max_rest_distance, -nxt_steps, nxt))
                seen[nxt] = nxt_steps

    return None


def min_instr(block):
    robots, shelters = set(), set()
    for x, y, c in [(x, y, c) for y, line in enumerate(block) for x, c in enumerate(line)]:
        if c == ROBOT:   robots.add((x, y))
        if c == SHELTER: shelters.add((x, y))

    min_steps = 0
    robot2shelter, paths = dict(), dict()
    for robot in robots:
        steps, path, shelter = bfs(robot, shelters, block)
        robot2shelter[robot] = shelter
        paths[robot] = path
        min_steps += steps

    return min_steps, robot2shelter, paths


blocks = [[]]
with open('./input.txt') as f:
    for l in map(lambda l: l.strip(), f.readlines()):
        if l:
            blocks[-1].append(l)
        else:
            blocks.append([])

part1 = 1
robot2shelters = []
for block in blocks:
    min_steps, robot2shelter, paths = min_instr(block)
    part1 *= min_steps
    robot2shelters.append(robot2shelter)

print(f'part 1: {part1}')
assert part1 in [31473598464, 48384]

part2 = 1
for block, robot2shelter in zip(blocks, robot2shelters):
    steps = broadcast_bfs(robot2shelter, block)
    print(steps)
    part2 *= steps

print(f'part 2: {part2}')
assert part2 in [1, 11424, 798033600]
print(datetime.datetime.now() - begin_time)
