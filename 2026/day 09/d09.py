import datetime
from collections import deque, defaultdict, Counter
from itertools import combinations

from aopython import tuple_add
from pretty import BOX_CHARS
from render import render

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
# infer_trace: das Feld kann mit den gesetzten Nachbarn gar nicht belegt werden
CONTRADICTION = 'CONTRADICTION'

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
            if nxt == pos:
                # geschlossene Schleife, keine Enden
                break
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
        if t1 == t2:
            # die Schleife ist geschlossen
            traces[t1] = traces[t1] | area_path
            continue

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
            # closing the loop is only allowed for the very last connection
            closes_last = len(traces) == len(connected_ends) and len(conn_ends) == 1
            return closes_last and arrangement.keys() == visited

        other1 = other_end(t1, entry)
        other2 = other_end(t2, cur)
        conn_ends -= {t1, t2}
        conn_ends.add(frozenset({other1, other2}))

    return arrangement.keys() == visited

def fits(p, tile, arrangement):
    """if tile compatible to all (already placed) neighbors (grid AND arrangement)"""
    for d in DIRS:
        nb = tuple_add(p, d)
        points_there = d in CONNECTED_TO[tile]
        if not in_grid(*nb):
            if points_there:
                return False
            continue
        nb_tile = _tile(nb, overlay=arrangement)
        if nb_tile == '.':
            # not decidable yet
            continue
        points_here = INVDIRS[d] in CONNECTED_TO[nb_tile]
        if points_there != points_here:
            return False
    return True

def propagate(open_fields, arrangement):
    """infers as many positions in area (open_fields) as possible, returns False if CONTRADICTION"""
    one_found = True
    while open_fields and one_found:
        one_found = False
        for field in list(open_fields):
            tile = infer_trace(field, arrangement)
            if tile == CONTRADICTION:
                return False
            if tile is not None:
                arrangement[field] = tile
                open_fields.remove(field)
                one_found = True
    return True

def fill_permutations(area, possible_tiles, connections, connected_ends, arrangement=None):
    if arrangement is None:
        arrangement = dict()
    # dont forget to copy!
    arrangement = dict(arrangement)
    open_fields = {p for p in area if p not in arrangement}
    if not propagate(open_fields, arrangement):
        return []
    if not open_fields:
        if no_loops(arrangement, connections, connected_ends):
            return [arrangement]
        return []

    # the open field with the least possibilities is the best
    best_field, best_tiles = None, None
    for field in open_fields:
        tiles = [t for t in possible_tiles[field] if fits(field, t, arrangement)]
        if best_tiles is None or len(tiles) < len(best_tiles):
            best_field, best_tiles = field, tiles
        if not tiles:
            return []

    solutions = []
    for tile in best_tiles:
        arrangement[best_field] = tile
        solutions.extend(fill_permutations(area, possible_tiles, connections, connected_ends, arrangement))
    return solutions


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
    arrangements = fill_permutations(area, possible_tiles, connections, connected_ends)
    assert arrangements, f'no solution for area with tile {next(iter(area))}'
    if len(arrangements) == 1:
        fill_arrangement_into_grid(arrangements[0], connections)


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
    if len(musts) > 2 or len(pos_dirs) < 2:
        # more than two musts (probably since other tiles were filled) or dead end
        return CONTRADICTION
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
        # ignore CONTRADICTION on grid tile stays '.'
        if (tile := infer_trace((x, y), overlay)) not in (None, CONTRADICTION):
            set_position(x, y, tile)
            changed = True

    return changed

grid = []
costs = 0
with open('./input.txt') as f:
    while line := f.readline().rstrip():
        grid.append(list(line))

# draw()
render(grid, 'start.png')
while infer_traces():
    pass
    # print('---------------')
    # draw()

part1 = calc_cost()
assert part1 in [8070255489, 1853455]
render(grid, 'preprocessed.png')

traces, areas = explore()
while True:
    before = (len(traces), len(areas))
    process_areas()
    traces, areas = explore()
    if (len(traces), len(areas)) == before:
        break

render(grid, 'postprocessed.png')
print_stats()
part2 = calc_cost()
print(f'part 2: {part2}')
assert part2 in [8748173892, 2663193]
print(datetime.datetime.now() - begin_time)
