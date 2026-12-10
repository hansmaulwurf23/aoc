import datetime
import re
from itertools import product, combinations
import re
import subprocess
from pathlib import Path

begin_time = datetime.datetime.now()


PATTERNS = (
    re.compile(r"from (\w+)$"),
    re.compile(r"between (\w+) and (\w+)$"),
)

def parse_refs(instruction: str) -> tuple[str, ...]:
    for pattern in PATTERNS:
        if m := pattern.search(instruction):
            return m.groups()
    raise ValueError(f"Unbekanntes Format: {instruction!r}")


def connected_to(node: str) -> set[str]:
    """All locations on the same island as node, edges count in both directions."""
    neighbours = {}
    for what, instrs in instructions.items():
        for instruction in instrs:
            others = parse_refs(instruction)
            for other in others:
                neighbours.setdefault(what, set()).add(other)
                neighbours.setdefault(other, set()).add(what)

    result = {node}
    frontier = {node}
    while frontier:
        frontier = {n for f in frontier for n in neighbours.get(f, set())} - result
        result |= frontier

    return result


def fetch_one_knowns():
    one_known = set()
    for what, instrs in instructions.items():
        if what in positions:
            one_known.add(what)
        for instruction in instrs:
            others = parse_refs(instruction)
            if len(others) == 2 and any(o in positions for o in others):
                # must be a between instruction
                one_known.add(what)

    print(f'one known: {len(one_known)}')
    return one_known


def remove_unconnected():
    used = connected_to('X')
    for unused in list(instructions.keys() - used):
        del instructions[unused]


def to_dot(name: str = "G") -> str:
    # (ref, node) -> number of refs: 2 == between, 1 == from (all 'at' are gone)
    edges = {}
    for node, instrs in instructions.items():
        for instruction in instrs:
            refs = parse_refs(instruction)
            for ref in refs:
                edges[(ref, node)] = len(refs)
    edge_style = {2: '', 1: ' [color=red, style=dashed]'}
    lines = [
        f"digraph {name} {{",
        "    overlap=scale; splines=false;",
        *(f'    "{n}" {'[fillcolor=red, style=filled, fontcolor=white, fontsize="40pt"]' if n == 'X' else '[fillcolor=green, style=filled, fontcolor=white]' if n in positions else ''};' for n in instructions),
        *(f'    "{a}" -> "{b}"{edge_style[counts]};' for (a, b), counts in edges.items()),
        "}",
    ]
    return "\n".join(lines)


def render(out="graph.svg", engine="neato"):
    dot = Path(out).with_suffix(".dot")
    dot.write_text(to_dot(), encoding="utf-8")
    subprocess.run([engine, "-Tsvg", dot, "-o", out], check=True, timeout=60)


def _between(instruction: str) -> set[str]:
    return set(instruction.replace('between ', '').split(' and '))


def _frm(instruction: str):
    p, other = instruction.split(' from ')
    px, py = map(int, p.split(','))
    return other, px, py


def _at(instruction: str):
    return map(int, instruction.replace('at ', '').split(','))


def resolve(what: str) -> tuple[int, int]:
    if what in positions:
        return positions[what]

    # .get: locations without instructions of their own are not in the dict
    for instruction in instructions.get(what, []):
        if instruction.startswith('at'):
            x,y = _at(instruction)
            assert what not in positions or positions[what] == (x, y)
            positions[what] = (x,y)
        elif instruction.startswith('between'):
            a, b = instruction.replace('between ', '').split(' and ')
            pa, pb = resolve(a), resolve(b)
            assert what not in positions or positions[what] == ((pa[0] + pb[0]) // 2, (pa[1] + pb[1]) // 2)
            positions[what] = ((pa[0] + pb[0]) // 2, (pa[1] + pb[1]) // 2)
        elif 'from' in instruction:
            other, relx, rely = _frm(instruction)
            po = resolve(other)
            assert what not in positions or positions[what] == (relx + po[0], rely + po[1])
            positions[what] = (relx + po[0], rely + po[1])
        else:
            raise ValueError(f'unknown instruction {instruction}')

    return positions[what]


def infer(what: str, visited: set[str] = None) -> tuple[int, int] | None:
    """Tries to find the position of what, forwards through its own instructions
    and backwards through the instructions of others that use what.

    visited: locations already tried in this search, going back there gives nothing new
    and would loop forever (e.g. A from B, B only known through A). Each location is
    tried only once per search, so a search may miss something -> repeat it as long as
    it finds new positions.
    Returns None if what could not be inferred.
    """
    # print(f'inferring {what}')
    if what in positions:
        return positions[what]
    if visited is None:
        visited = set()
    if what in visited:
        return None
    visited.add(what)

    # copy: drop_instruction removes from the list inside the loop
    for instruction in list(instructions.get(what, [])):
        if instruction.startswith('between'):
            a, b = instruction.replace('between ', '').split(' and ')
            for partner in (a, b):
                if partner not in positions:
                    infer(partner, visited)
            if a in positions and b in positions:
                pa, pb = positions[a], positions[b]
                set_position(what, ((pa[0] + pb[0]) // 2, (pa[1] + pb[1]) // 2))
                drop_instruction(what, instruction)
        elif 'from' in instruction:
            other, relx, rely = _frm(instruction)
            if other not in positions:
                infer(other, visited)
            if other in positions:
                po = positions[other]
                set_position(what, (relx + po[0], rely + po[1]))
                drop_instruction(what, instruction)

    if what not in positions:
        # backwards: instructions of other locations that use what
        # split(): whole names only, 'DC' must not match 'FTJDC'
        users = [(other, instruction) for other, instrs in instructions.items()
                 for instruction in instrs if what in instruction.split()]
        for other, instruction in users:
            if what in positions:
                break
            if instruction.startswith('between'):
                a, b = instruction.replace('between ', '').split(' and ')
                partner = a if b == what else b
                for x in (partner, other):
                    if x not in positions:
                        infer(x, visited)
                if partner in positions and other in positions:
                    pp, pother = positions[partner], positions[other]
                    # other = (partner + what) // 2 -> what = 2 * other - partner
                    set_position(what, (2 * pother[0] - pp[0], 2 * pother[1] - pp[1]))
            elif 'from' in instruction:
                _, relx, rely = _frm(instruction)
                if other not in positions:
                    infer(other, visited)
                if other in positions:
                    pother = positions[other]
                    # other = p + what -> what = other - p
                    set_position(what, (pother[0] - relx, pother[1] - rely))

    return positions.get(what)


def simplify_multi_between(what: str) -> list[tuple[str, str]]:
    """Finds aliases in the between-instructions of one location.

    A is between O and P  and  A is between P and Q  ->  O + P = P + Q  ->  O = Q
    (exact only if both sums are even, // 2 may round).
    Returns pairs (duplicate, other) with other being a known location (instructions or position), if possible.
    Side effect: removes repeated between-instructions of what (also with swapped partners) from instructions.
    """
    aliases = []
    unique = []
    for instruction in [i for i in instructions[what] if i.startswith('between')]:
        if _between(instruction) in [_between(u) for u in unique]:
            drop_instruction(what, instruction)     # the very same instruction again (maybe swapped)
        else:
            unique.append(instruction)
    for ai, bi in combinations(unique, 2):
        a, b = _between(ai), _between(bi)
        same = a & b
        if len(same) != 1:      # no common partner
            continue
        duplicate, other = sorted((a | b) - same)
        if other not in instructions and other not in positions:
            duplicate, other = other, duplicate
        aliases.append((duplicate, other))
    if aliases:
        print(aliases)
    return aliases


def find_from_aliases() -> list[tuple[str, str]]:
    """Finds aliases among the from-instructions of all locations.

    A is +1,+2 from O  and  B is +1,+2 from O  ->  A = B  (exact, no rounding involved)
    Returns pairs (duplicate, other).
    """
    aliases = []
    first_seen = {}     # (other, relx, rely) -> first location with this instruction
    for what, instrs in instructions.items():
        for instruction in instrs:
            if 'from' not in instruction:
                continue
            key = _frm(instruction)
            if key not in first_seen:
                first_seen[key] = what
            elif first_seen[key] != what:
                aliases.append((what, first_seen[key]))
    return aliases


def merge_alias(duplicate: str, other: str, keep: str):
    """Merges location duplicate into other, keep stays reachable as '+0,+0 from other'."""
    if duplicate in instructions:
        merged = instructions.setdefault(other, [])
        for instruction in instructions.pop(duplicate):
            if instruction not in merged:       # both had the very same instruction
                merged.append(instruction)
    if duplicate in positions:
        set_position(other, positions.pop(duplicate))
    rename(duplicate, other)
    if duplicate == keep:
        instructions[keep] = ['+0,+0 from ' + other]


def rename(old: str, new: str):
    """Replaces every reference to location old by new in all instructions."""
    pattern = re.compile(rf'\b{old}\b')
    for what, instrs in instructions.items():
        instructions[what] = [pattern.sub(new, instruction) for instruction in instrs]


def set_position(what: str, position: tuple[int, int]):
    """Stores a position, a different one for an already known location is a contradiction."""
    assert what not in positions or positions[what] == position, f'{what}: {positions[what]} != {position}'
    print(f'setting position of {what} to {position}')
    positions[what] = position


def drop_instruction(what: str, instruction: str):
    """Removes a used up instruction, and the location itself once nothing is left."""
    instructions[what].remove(instruction)
    if not instructions[what]:
        del instructions[what]


def simplify_instructions(keep: str = 'X'):
    print(len(instructions))
    # list(...): keys are added and removed while looping
    for what in list(instructions):
        # loop over a copy, we remove from instructions[what] inside the loop
        for instruction in [i for i in instructions[what] if i.startswith('at')]:
            x, y = _at(instruction)
            set_position(what, (x, y))
            drop_instruction(what, instruction)
    print(len(instructions))

    changed = True
    while changed:
        changed = False

        for what in list(instructions):
            # calculate known from instruction into positions and remove them
            for instruction in [i for i in instructions[what] if 'from' in i]:
                other, relx, rely = _frm(instruction)
                try:
                    po = resolve(other)
                except KeyError:
                    # other was not found
                    continue
                set_position(what, (relx + po[0], rely + po[1]))
                drop_instruction(what, instruction)
                changed = True

        for what in list(instructions):
            # remove inferred aliases if multiple betweens mean the same node with different name
            if what not in instructions:        # already merged away as a duplicate
                continue
            for duplicate, other in simplify_multi_between(what):
                merge_alias(duplicate, other, keep)
                changed = True

        merged_away = set()
        for duplicate, other in find_from_aliases():
            # one merge per name and round, names may be gone after an earlier merge
            if duplicate in merged_away or other in merged_away:
                continue
            merge_alias(duplicate, other, keep)
            merged_away.add(duplicate)
            changed = True

        for what in list(instructions):
            # calculate known betweens if what is unknown or what is known and one of the between
            # operands is unknown
            for instruction in [i for i in instructions[what] if i.startswith('between')]:
                a, b = instruction.replace('between ', '').split(' and ')
                known = [x for x in (a, b) if x in positions]
                if len(known) == 2:
                    # both known -> calculate position
                    pa, pb = positions[a], positions[b]
                    set_position(what, ((pa[0] + pb[0]) // 2, (pa[1] + pb[1]) // 2))
                elif len(known) == 1 and what in positions:
                    # what and one is known -> calc other
                    pknown, pwhat = positions[known[0]], positions[what]
                    unknown = a if known[0] == b else b
                    # what = (a + b) // 2 -> a = 2 * what - b
                    set_position(unknown, (2 * pwhat[0] - pknown[0], 2 * pwhat[1] - pknown[1]))
                else:
                    continue
                drop_instruction(what, instruction)
                changed = True

        for what in list(positions.keys() & instructions.keys()):
            for instruction in [i for i in instructions[what] if 'from' in i]:
                other, relx, rely = _frm(instruction)
                set_position(other, (positions[what][0] - relx, positions[what][1] - rely))
                drop_instruction(what, instruction)
                changed = True

        print(len(instructions))


instructions, positions = dict(), dict()
with open('./input.txt') as f:
    while line := f.readline().rstrip():
        what, instr = line.split(' is ')
        instructions.setdefault(what, []).append(instr)
simplify_instructions()
shovel = resolve('SHOVEL')
print(f'part 1: {shovel[0]},{shovel[1]}')
assert shovel == (14615,12431)

remove_unconnected()
one_knowns = fetch_one_knowns()
with open('./nxts.txt', 'w') as f:
    for known, instrs in [(k, instructions[k]) for k in one_knowns]:
        for instruction in instrs:
            f.write(f'{known}: {instruction}\n')

# known = -1
# while 'X' not in positions and len(positions) != known:
#     known = len(positions)
#     infer('X')
# print(positions.get('X'))
render(out='graph.svg', engine='neato')
print(datetime.datetime.now() - begin_time)
