import copy
import datetime
from collections import defaultdict, deque
from itertools import combinations, product

from aopython import manhattan_distance

begin_time = datetime.datetime.now()
L1, L2, L3 = [47,30], [29,59], [56,35]
# L1, L2, L3 = [11,20], [10,22], [12,20]

def edge_count(network:dict, n: int) -> int:
    return len(network[n])


def find_center(network) -> int:
    frontiers = list(filter(lambda n: edge_count(network, n) <= 3, network))
    for n in frontiers:
        connected = network[n]
        for c in connected:
            network[c].remove(n)
        del network[n]

    if len(network) > 1:
        return find_center(network)

    return next(iter(network))


def bfs(start, end):
    global network

    q = deque([(start, 0)])
    seen = set()

    while q:
        cur, steps = q.popleft()

        if cur == end:
            return steps

        for nxt in network[cur]:
            if nxt not in seen:
                q.append((nxt, steps + 1))
                seen.add(nxt)


# wire length is coordinate diff / nodes from one to another
def clac_wire_len(p1, p2):
    man_dist = manhattan_distance(p1, p2)
    node_dist = bfs(1, 2)

    return man_dist // node_dist


def corner_signs(light_distances) -> tuple[int, int]:
    """Finds out which corner of the square a corner node is (y grows downwards).

    All lights lie inside the square, so seen from one corner every light is on the same side:
      sx = +1: corner is left of the lights  -> |xi - Ex| = xi - Ex
      sx = -1: corner is right of the lights -> |xi - Ex| = Ex - xi
      sy = +1: corner is above the lights    -> |yi - Ey| = yi - Ey
      sy = -1: corner is below the lights    -> |yi - Ey| = Ey - yi
    Then d_i = sx * (xi - Ex) + sy * (yi - Ey) and for two lights the corner drops out:
      d_i - d_j = sx * (xi - xj) + sy * (yi - yj)
    """
    lights = [L1, L2, L3]
    matching = []
    for sx, sy in product([1, -1], repeat=2):
        if all(light_distances[i] - light_distances[j] == sx * (lights[i][0] - lights[j][0]) + sy * (lights[i][1] - lights[j][1])
               for i, j in combinations(range(len(lights)), 2)):
            matching.append((sx, sy))
    assert len(matching) == 1, f'corner not unique: {matching}'
    return matching[0]


network = defaultdict(list)
with open('./input.txt') as f:
    while line := f.readline().rstrip():
        frm, tos = line.split('-')
        frm = int(frm)
        tos = list(map(int, tos.split(',')))
        network[int(frm)].extend(tos)
        for t in tos:
            network[t].append(frm)

part1 = find_center(copy.deepcopy(network))
print(f'part1: {part1}')
# wire length is 1 in my input, so the number of wires (bfs) equals the manhattan distance
assert clac_wire_len(L1, L2) == 1

# --- part 2 ---
# the four corners are the only lights with just two wires
corners = {k for k, v in network.items() if len(v) == 2}
square_size = min(bfs(a, b) for a, b in combinations(corners, 2))

# name the corners by their position (sx, sy), see corner_signs()
POSITIONS = {(1, 1): 'top_left', (-1, 1): 'top_right', (1, -1): 'bottom_left', (-1, -1): 'bottom_right'}
corner_at = {}
for corner in corners:
    light_distances = [bfs(corner, light) for light in [1, 2, 3]]
    corner_at[POSITIONS[corner_signs(light_distances)]] = corner
print(f'corners: {corner_at}, square size: {square_size}')

# top left corner is (X, Y), top right corner is (X + square_size, Y), seen from L1 = (x1, y1):
#   top left:  (x1 - X) + (y1 - Y)                 = d  ->  X + Y = x1 + y1 - d
#   top right: ((X + square_size) - x1) + (y1 - Y) = d  ->  X - Y = x1 - y1 + d - square_size
x1, y1 = L1
x_plus_y = x1 + y1 - bfs(corner_at['top_left'], 1)
x_minus_y = x1 - y1 + bfs(corner_at['top_right'], 1) - square_size
X, Y = (x_plus_y + x_minus_y) // 2, (x_plus_y - x_minus_y) // 2
print(f'top left corner at {X},{Y}')

# the same with the distances from the two top corners to light 2026 at (x, y):
#   top left:  (x - X) + (y - Y)                 = d  ->  x + y = X + Y + d
#   top right: ((X + square_size) - x) + (y - Y) = d  ->  x - y = X - Y + square_size - d
x_plus_y = X + Y + bfs(corner_at['top_left'], 2026)
x_minus_y = X - Y + square_size - bfs(corner_at['top_right'], 2026)
x, y = (x_plus_y + x_minus_y) // 2, (x_plus_y - x_minus_y) // 2
part2 = f'{x},{y}'
print(f'part2: {part2}')
assert part2 in ['45,55', '12,22']

print(datetime.datetime.now() - begin_time)
