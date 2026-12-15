import datetime
from collections import deque, defaultdict, Counter
from itertools import combinations

from aopython import tuple_add
from pretty import BOX_CHARS

begin_time = datetime.datetime.now()
NORTH, EAST, SOUTH, WEST = [(0, -1), (1, 0), (0, 1), (-1, 0)]
DIRS = {NORTH, EAST, SOUTH, WEST}
DNAMES = {(0, -1):'NORTH', (1, 0):'EAST', (0, 1):'SOUTH', (-1, 0):'WEST'}
CONNECTED_TO = {
    'F': {SOUTH, EAST},
    'L': {NORTH, EAST},
    '7': {SOUTH, WEST},
    'J': {NORTH, WEST},
    '|': {NORTH, SOUTH},
    '-': {EAST, WEST},
    '#': set(),
    '.': {NORTH, EAST, SOUTH, WEST},
}
RCONNS = {frozenset(v): k for k, v in CONNECTED_TO.items()}
INVDIRS = {NORTH: SOUTH, EAST: WEST, SOUTH: NORTH, WEST: EAST}
COST = { '|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13 }

def draw(filename = None, pretty = True):
    lines = [''.join(BOX_CHARS.get(c, c) if pretty else c for c in line) for line in grid]
    if filename is None:
        print('\n'.join(lines))
    else:
        with open(filename, 'w') as file:
            file.write('\n'.join(lines) + '\n')

def print_stats():
    opens = sum(len(a) for a, _ in areas)
    trace_lens = Counter([len(a) for _, a in traces.items()])
    print(f'{opens} open / trace lengths {trace_lens}')

def in_grid(x, y) -> bool:
    return 0 <= y < len(grid) and 0 <= x < len(grid[0])

def _tile(p: tuple[int, int], overlay=None):
    if overlay is not None and p in overlay:
        return overlay[p]
    # y then x!
    return grid[p[1]][p[0]]

def set_position(x, y, c):
    grid[y][x] = c
    # print(f'setting {grid[y][x]} at {x},{y}')

def calc_cost():
    costs = 0
    for x, y, c in [(x, y, c) for y, line in enumerate(grid) for x, c in enumerate(line) if c != '#' and c != '.']:
        costs += (COST[c] * (1 + y + (x*1000)))

    return costs

def get_area(entry) -> tuple[frozenset, dict]:
    q = deque()
    q.append(entry)
    seen = set()
    connections = dict()

    while q:
        cur = q.popleft()

        for dir in DIRS:
            nxt = tuple_add(cur, dir)
            if not in_grid(*nxt) or nxt in seen: continue
            if _tile(nxt) == '.':
                q.append(nxt)
                seen.add(nxt)
            elif CONNECTED_TO[_tile(nxt)] & {INVDIRS[dir]}:
                # two traces ending at the same '.' would have been filled while preprocessing
                assert connections.get(cur, dir) == dir, f'{cur} connects to two traces'
                connections[cur] = dir

    return frozenset(seen), connections

def get_trace(pos) -> tuple[frozenset, frozenset]:
    trace = set()
    ends = set()
    for dir in CONNECTED_TO[_tile(pos)]:
        cur = tuple(pos)
        while True:
            trace.add(cur)
            nxt = tuple_add(cur, dir)
            assert in_grid(*nxt), f'trace leaves the grid at {cur}'
            if _tile(nxt) in ('#', '.'):
                assert _tile(nxt) == '.'
                ends.add(cur)
                break
            dir = next(iter(CONNECTED_TO[_tile(nxt)] - {INVDIRS[dir]}))
            cur = nxt

    return frozenset(trace), frozenset(ends)

def explore():
    free_areas = []
    traces = dict()
    visited = set()
    for pos, c in [((x, y), c) for y, line in enumerate(grid) for x, c in enumerate(line)]:
        if pos in visited: continue
        # not storing in visited since this is way cheaper i guess
        if c == '#': continue
        if c == '.':
            area, connections = get_area(pos)
            visited |= area
            free_areas.append((area, connections))
        else:
            trace, ends = get_trace(pos)
            # assert len(ends) == 2, f'{pos} has {len(ends)} ends'
            visited |= trace
            traces[ends] = trace

    print(len(free_areas), len(traces))
    return traces, free_areas

def other_end(ends, end):
    """The other end of a trace, or end itself if the trace is a single tile."""
    return next(iter(ends - {end}), end)

def fill_arrangement_into_grid(arrangement, connections):
    for pos, c in arrangement.items():
        set_position(*pos, c)

    # and merge traces
    for entry, cur, area_path in area_paths(arrangement, connections):
        t1 = next(t for t in traces if entry in t)
        t2 = next(t for t in traces if cur in t)
        # t1 (other1) -> t1 (entry) -> area_path -> t2 (cur) -> t2 (other2)
        other1 = other_end(t1, entry)
        other2 = other_end(t2, cur)
        assert t1 != t2, f'{t1}'

        traces[frozenset({other1, other2})] = traces.pop(t1) | traces.pop(t2) | area_path


def area_paths(arrangement, connections):
    """Yields (entry, end, area_path) for every path through the filled area, each path only once.
    entry and end are the trace tiles at both sides of the path, area_path are the '.' in between."""
    visited = set()
    for cur, to_trace in connections.items():
        # dont run the same path from "front" and from "end" twice
        if cur in visited: continue
        area_path = set()
        # start at the trace tile and walk into the area
        entry, dir = tuple_add(cur, to_trace), INVDIRS[to_trace]
        while cur in arrangement:
            area_path.add(cur)
            dir = next(iter(CONNECTED_TO[_tile(cur, arrangement)] - {INVDIRS[dir]}))
            cur = tuple_add(cur, dir)
        visited |= area_path
        yield entry, cur, area_path

def no_loops(arrangement, connections, connected_ends):
    conn_ends = set(connected_ends)
    visited = set()
    for entry, cur, area_path in area_paths(arrangement, connections):
        visited |= area_path
        t1 = next(t for t in conn_ends if entry in t)
        t2 = next(t for t in conn_ends if cur in t)

        if t1 == t2:
            return False

        other1 = other_end(t1, entry)
        other2 = other_end(t2, cur)
        conn_ends -= {t1, t2}
        conn_ends.add(frozenset({other1, other2}))

    return arrangement.keys() == visited

def fill_permutations(area, possible_tiles, connections, connected_ends):
    arrangements = []
    incomplete = defaultdict(list)
    for fixed in connections:
        for tile in possible_tiles[fixed]:
            arrangement = dict()
            arrangement[fixed] = tile
            others = {p for p in area if p != fixed}
            one_found = True
            while others and one_found:
                one_found = False
                for other in list(others):
                    other_tile = infer_trace(other, arrangement)
                    if other_tile is not None:
                        arrangement[other] = other_tile
                        others.remove(other)
                        one_found = True
            if not others and no_loops(arrangement, connections, connected_ends):
                # add to arrangements only if valid
                arrangements.append(arrangement)
            elif others:
                incomplete[fixed].append(arrangement)

        if len(arrangements) == 1 and len(incomplete) == 0:
            fill_arrangement_into_grid(arrangements[0], connections)
        # if len(arrangements) >= 1:
        #     break
    return arrangements


def fill_area(area, connections, connected_ends):
    # fill area with all possibilities
    possi = {pos: possible_directions(*pos) for pos in area}
    musts = connections     # {'.': direction it must connect to}
    possible_tiles = {
        pos: {RCONNS[frozenset({a, b})]
              for a, b in combinations(dirs, 2)
              if pos not in musts or a == musts[pos] or b == musts[pos]}
        for pos, dirs in possi.items()
    }
    fill_permutations(area, possible_tiles, connections, connected_ends)


def process_areas():
    for area, connections in areas:
        # traces is {ends: trace}, the loop check needs the ends of the connected traces
        entries = {tuple_add(pos, to_trace) for pos, to_trace in connections.items()}
        connected_ends = [ends for ends, trace in traces.items() if entries & trace]
        # print(f'area of {len(area)} with {len(connections)} connections to {len(connected_ends)} traces')
        fill_area(area, connections, connected_ends)
        # break

def possible_directions(x, y, overlay=None):
    directions = set()
    for d in DIRS:
        adj = tuple_add(d, (x, y))
        if in_grid(*adj) and CONNECTED_TO[_tile(adj, overlay)] & {INVDIRS[d]}:
            directions.add(d)
    return directions

def infer_trace(p: tuple[int, int], overlay=None):
    pos_dirs = possible_directions(*p, overlay)
    musts = {dir for dir in pos_dirs if _tile(tuple_add(dir, p), overlay) not in {'.', '#'}}
    if len(musts) == 2:
        # defined by neighbor tiles
        return RCONNS[frozenset(musts)]
    if len(pos_dirs) == 2:
        # defined by position
        if frozenset(pos_dirs) in RCONNS:
            return RCONNS[frozenset(pos_dirs)]
    return None

def infer_traces(overlay=None):
    changed = False
    for c, x, y in [(c, x, y) for y, line in enumerate(grid) for x, c in enumerate(line) if c == '.']:
        if tile := infer_trace((x, y), overlay):
            set_position(x, y, tile)
            changed = True

    return changed

grid = []
costs = 0
with open('./input.txt') as f:
    while line := f.readline().rstrip():
        grid.append(list(line))

# draw()
while infer_traces():
    pass
    # print('---------------')
    # draw()

part1 = calc_cost()
assert part1 in [8070255489, 1853455]

draw('preprocessed.txt', pretty=True)

traces, areas = explore()
while True:
    before = (len(traces), len(areas))
    process_areas()
    traces, areas = explore()
    if (len(traces), len(areas)) == before:
        break

draw('postprocessed.txt', pretty=True)
print_stats()
print(datetime.datetime.now() - begin_time)
