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


def find_cycle(start, block):
    q = deque([start])
    nodes = {start}
    edges = set()

    while q:
        cur = q.popleft()

        for d in DIRS:
            nxt = tuple_add(cur, d)
            if in_grid(nxt, block) and _tile(nxt, block) != WALL:
                edges.add(frozenset({cur, nxt}))
                if nxt not in nodes:
                    q.append(nxt)
                    nodes.add(nxt)

    return len(edges) + 1 != len(nodes)

def find_cycles(robot2shelter, block):
    for robot, _ in robot2shelter.items():
        if find_cycle(robot, block):
            return True
    return False


def join_sets(seen):
    return reduce(lambda x, y: x | y, seen, set())

def soft_move(robot, dir, block):
    newpos = tuple_add(robot, dir)
    if in_grid(newpos, block) and _tile(newpos, block) in (FREE, SHELTER, ROBOT):
        return newpos
    else:
        return robot

def path_bfs(robot2shelter: dict, paths: dict, block: list):
    # sharing same idx
    robots, shelters, restpaths = [], [], []
    for robot, shelter in robot2shelter.items():
        robots.append(robot)
        shelters.append(shelter)
        restpaths.append(deque(paths[robot]))

    shelters = tuple(shelters)
    robots = tuple(robots)
    restpaths = tuple(restpaths)

    q = deque()
    q.append((robots, restpaths, None, 0))
    seen = {robots}

    while q:
        robots, restpaths, lastdir, steps = q.popleft()

        if robots == shelters:
            return steps

        # whats the next directions?
        nxt_dirs = (d[0] for d in restpaths if d and (lastdir is None or d[0] != INVDIRS[lastdir]))

        for d in nxt_dirs:
            new_robots = tuple(soft_move(r, d, block) for r in robots)
            if new_robots == robots:
                # print(pretty_block(block, new_robots))
                # assert False, 'all robots didnt move'
                continue
            elif new_robots in seen:
                continue

            changes = (tuple(vector(old, new)) for old, new in zip(robots, new_robots))
            new_restpaths = tuple(deque(r) for r in restpaths)

            for robot, change, restpath, shelter in zip(new_robots, changes, new_restpaths, shelters):
                if change == (0, 0):
                    # nothing
                    pass
                elif not restpath:
                    if robot == shelter:
                        print(f'{robot} at shelter.')
                    else:
                        # print(pretty_block(block, new_robots))
                        # print(f'no more path left robot {robot} / shelter {shelter} others: {new_robots}')
                        restpath.appendleft(INVDIRS[change])
                elif change == restpath[0]:
                    # me moved in the direction this robots needs to go
                    restpath.popleft()
                else:
                    # we moved somewhere else, so that the inverse operation needs to be prepended
                    restpath.appendleft(INVDIRS[change])

            q.append((new_robots, new_restpaths, d, steps + 1))
            seen.add(new_robots)


def dfs(robots: frozenset, shelters: frozenset, block: list, bests: dict, lvl = 0):
    if robots in bests and lvl >= bests[robots]:
      return None
    bests[robots] = lvl

    if robots == shelters:
        print(f'found in lvl {lvl}')
        return 0

    if shelters in bests and lvl >= bests[shelters]:
        return None

    if lvl > 50:
        return None

    min_steps = None
    for d in DIRS:
        new_robots = frozenset({soft_move(r, d, block) for r in robots})
        if robots - new_robots:
            # print(pretty_block(block, join_sets(visited), highhighlights=new_robots))
            steps = dfs(new_robots, shelters, block, bests, lvl+1)
            if steps is not None and (min_steps is None or steps < min_steps):
                min_steps = steps

    return 1 + min_steps if min_steps is not None else None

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
        print(''.join(pretty_path(path)), steps, robot, shelter)
        min_steps += steps

    # print(pretty_block(block))
    return min_steps, robot2shelter, paths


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
robot_paths = []
for block in blocks:
    min_steps, robot2shelter, paths = min_instr(block)
    part1 *= min_steps
    print(f'block done: {min_steps} =====================================')
    robot2shelters.append(robot2shelter)
    robot_paths.append(paths)

print(part1)
# assert part1 in [31473598464, 48384]

# answs = [chardir2path(p) for p in ['RRRRDLLLLDDDDRRUURRDD', 'DDRRRRDDLLDRDRRR', 'RRRLDLLDDDDRRDDRRRRUULLLUURRRRDDDD']]
part2 = 1
for block, robot2shelter, paths in zip(blocks, robot2shelters, robot_paths, strict=False):
    steps = broadcast_bfs(robot2shelter, block)
    print(steps)
    part2 *= steps
    # print(pretty_block(block, join_sets(seen)))

print(part2)
assert part2 in [1, 11424, 798033600]
print(datetime.datetime.now() - begin_time)
