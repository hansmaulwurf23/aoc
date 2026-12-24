import datetime
from collections import deque, defaultdict
from heapq import heappop, heappush

import math

from aopython import tuple_add

WALL = '#'
E, W, S, N = (1, 0), (-1, 0), (0, 1), (0, -1)
DIRS = {N, E, S, W}
INVERSE_DIR = {N: S, S: N, E: W, W: E}


begin_time = datetime.datetime.now()


def adjacents(block, pos):
    '''
    Yields the adjacents for the given pos(ition) within the given block.
    It only checks for honoring the boundaries of the block, so that it can be used in mundane and recursive blocks.
    '''
    for d in DIRS:
        nxt = tuple_add(pos, d)
        x, y = nxt
        if 0 <= x < len(block) and 0 <= y < len(block):
            yield nxt, d


def bfs_to_gate_mundane(block):
    gates = {(0, MID), (MID, 0), (MID, BORDER), (BORDER, MID)}

    result = defaultdict(dict)
    for start in gates:
        q = deque([(start, 0)])
        seen = {start}

        while q:
            cur, steps = q.popleft()

            # found a gate?
            if cur in gates and steps > 0:
                result[start][cur] = steps
                result[cur][start] = steps

            for nxt in [(x, y) for (x, y), d in adjacents(block, cur) if block[y][x] != WALL and (x, y) not in seen]:
                q.append((nxt, steps + 1))
                seen.add(nxt)

    return result


def build_distance_map(mundane):
    '''
    build distance matrix, by starting every block on all gates and finding the other gates (N, E, S, W)
    '''
    distances = dict()
    for name, block in mundane.items():
        dists = bfs_to_gate_mundane(block)
        distances[name] = dict(dists)

    return distances


def bfs_to_gate_recursive(block, distances):
    gates = [(0, MID), (MID, 0), (MID, BORDER), (BORDER, MID)]
    initial_dirs = [W, N, S, E]

    result = defaultdict(dict)
    for start, initial_dir in zip(gates, initial_dirs):
        q = [(0, start, initial_dir)]
        best = {(start, initial_dir): 0}

        while q:
            steps, cur, facing = heappop(q)
            x, y = cur
            room = block[y][x]

            if steps > best[(cur, facing)]:
                # been there done that (only faster ;-))
                continue

            # found a gate?
            if cur in gates and steps > 0 and facing in distances[room] and GATE_TO_DIR[cur] in distances[room][facing]:
                result[start][cur] = min(result[start].get(cur, math.inf), steps + distances[room][facing][GATE_TO_DIR[cur]])
                result[cur][start] = result[start][cur]

            for tile_dir, dist in distances[room][facing].items():
                # get neighbor in that direction
                nbr_pos = tuple_add(cur, tile_dir)
                if not (0 <= nbr_pos[1] <= BORDER and 0 <= nbr_pos[0] <= BORDER):
                    continue
                nbr = block[nbr_pos[1]][nbr_pos[0]]
                # is next tile connected on that side?
                if INVERSE_DIR[tile_dir] in distances[nbr]:
                    new_steps = steps + dist + 1
                    state = (nbr_pos, INVERSE_DIR[tile_dir])
                    if new_steps < best.get(state, math.inf):
                        best[state] = new_steps
                        heappush(q, (new_steps, *state))


    return result


def count_gates(block, distances):
    '''
    checks where gates connected to outside the block lie
    '''
    return [{i for i, row in enumerate(block) if (0, MID) in distances[row[0]]},
            {i for i, row in enumerate(block) if (BORDER, MID) in distances[row[BORDER]]},
            {i for i, col in enumerate(block[0]) if (MID, 0) in distances[col]},
            {i for i, col in enumerate(block[BORDER]) if (MID, BORDER) in distances[col]}]


def simplify_distances(distances):
    '''
    Translates the distances dict with coordinates within a block to distances to/with facing directions
    '''
    return {
        name: {
            GATE_TO_DIR[frm]: {GATE_TO_DIR[to]: dist for to, dist in tos.items()}
            for frm, tos in dists.items()
        }
        for name, dists in distances.items()
    }

def read_file(file_path):
    recursive, mundane = dict(), dict()
    with open(file_path) as f:
        blocks = f.read().split('\n\n\n')

    for block in blocks:
        name, rec, mun = block.split('\n\n')
        name = name[len('Room "'):][0]
        recursive[name] = rec.split('\n')
        mundane[name] = mun.split('\n')

    # last block holds an empty line
    mundane[name].pop(-1)

    # MID and BORDER are used for both kinds of grids, so they need to have the same size
    assert all(len(recursive[n]) == len(mundane[n]) for n in recursive)
    return recursive, mundane, len(recursive[name]) // 2, len(recursive[name]) - 1

file_path = './input.txt'
recursive, mundane, MID, BORDER = read_file(file_path)
DIR_TO_GATE = {N: (MID, 0), W: (0, MID), S: (MID, BORDER), E: (BORDER, MID)}
GATE_TO_DIR = {v:k for k, v in DIR_TO_GATE.items()}
distances = build_distance_map(mundane)

for rec_lvl in range(9):
    # make sure on every level all blocks only have connected gates at the center of their borders
    # (this does not hold for the example, but the example works anyway)
    if file_path == './input.txt':
        for name in recursive:
            r = count_gates(recursive[name], distances)
            assert r == [{MID}, {MID}, {MID}, {MID}], f'{r}'

    distances = simplify_distances(distances)
    results = dict()
    for name in recursive:
        results[name] = (bfs_to_gate_recursive(recursive[name], distances))

    distances = results

part1 = results['T'][DIR_TO_GATE[W]][DIR_TO_GATE[E]]
print(f'part1 : {part1}')
assert part1 in [19472200, 969026638395306]
# print('31817135416880 too low')
print(datetime.datetime.now() - begin_time)
