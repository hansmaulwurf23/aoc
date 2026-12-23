import datetime
from collections import deque, Counter, defaultdict

from aopython import tuple_add, vector_mul

FREE, WALL = '.', '#'
E, W, S, N = (1, 0), (-1, 0), (0, 1), (0, -1)
DIRS = {N, E, S, W}
DIRNAMES = {(1, 0):'>', (-1, 0):'<', (0, 1):'v', (0, -1):'^'}

begin_time = datetime.datetime.now()

def bfs_to_gate(block):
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

            for d in DIRS:
                nxt = tuple_add(cur, d)
                x, y = nxt
                if 0 <= x < len(block) and 0 <= y < len(block) and nxt not in seen and block[y][x] != WALL:
                    q.append((nxt, steps + 1))
                    seen.add(nxt)

    return result


def build_distance_map(mundane):
    '''
    build distance matrix, by starting every block on all gates and finding the other gates (N, E, S, W)
    '''
    distances = dict()
    for name, block in mundane.items():
        dists = bfs_to_gate(block)
        # print(name, len(dists), dists)
        print(name, dists)
        distances[name] = dists

    print(Counter(len(x) for _, x in distances.items()))
    return distances


def shortest(block, distances):
    results = [{i for i, row in enumerate(block) if (0, MID) in distances[row[0]]},
               {i for i, row in enumerate(block) if (BORDER, MID) in distances[row[BORDER]]},
               {i for i, col in enumerate(block[0]) if (MID, 0) in distances[col]},
               {i for i, col in enumerate(block[BORDER]) if (MID, BORDER) in distances[col]},
               ]
    return results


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
    return recursive, mundane, len(recursive[name]) // 2, len(recursive[name]) - 1

recursive, mundane, MID, BORDER = read_file('./input.txt')
distances = build_distance_map(mundane)
for name in recursive:
    r = shortest(recursive[name], distances)
    print(r)
print(datetime.datetime.now() - begin_time)
