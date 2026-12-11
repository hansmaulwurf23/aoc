import datetime
import subprocess
from itertools import combinations, product
from pathlib import Path

from PIL import Image

begin_time = datetime.datetime.now()

# An instruction is a tuple (kind, operands), parsed once while reading:
#   (AT,      (x, y))
#   (FROM,    (other, (dx, dy)))
#   (BETWEEN, frozenset({a, b}))     frozenset: hashable, and 'a and b' == 'b and a'
# So two instructions are the same if they are ==, no matter where they come from.
AT, FROM, BETWEEN = 'at', 'from', 'between'


def parse(text: str) -> tuple:
    if text.startswith('at '):
        x, y = map(int, text.replace('at ', '').split(','))
        return AT, (x, y)
    if text.startswith('between '):
        a, b = text.replace('between ', '').split(' and ')
        assert a != b, f'between the same location twice: {text}'
        return BETWEEN, frozenset((a, b))
    if ' from ' in text:
        offset, other = text.split(' from ')
        dx, dy = map(int, offset.split(','))
        return FROM, (other, (dx, dy))
    raise ValueError(f'unknown instruction {text}')


def to_text(instruction: tuple) -> str:
    """The other way round, for printing."""
    kind, operands = instruction
    if kind == AT:
        return f'at {operands[0]},{operands[1]}'
    if kind == BETWEEN:
        a, b = sorted(operands)
        return f'between {a} and {b}'
    other, (dx, dy) = operands
    return f'{dx:+},{dy:+} from {other}'


def refs(instruction: tuple) -> tuple[str, ...]:
    """The locations an instruction refers to."""
    kind, operands = instruction
    if kind == BETWEEN:
        return tuple(operands)
    if kind == FROM:
        return (operands[0],)
    return ()


def midpoint(pa: tuple[int, int], pb: tuple[int, int]) -> tuple[int, int]:
    return (pa[0] + pb[0]) // 2, (pa[1] + pb[1]) // 2


def connected_to(node: str) -> set[str]:
    """All locations on the same island as node, edges count in both directions."""
    neighbours = {}
    for what, instrs in instructions.items():
        for instruction in instrs:
            for other in refs(instruction):
                neighbours.setdefault(what, set()).add(other)
                neighbours.setdefault(other, set()).add(what)

    result = {node}
    frontier = {node}
    while frontier:
        frontier = {n for f in frontier for n in neighbours.get(f, set())} - result
        result |= frontier

    return result


def remove_unconnected():
    used = connected_to('X')
    for unused in list(instructions.keys() - used):
        del instructions[unused]


def to_dot(name: str = "G") -> str:
    # (ref, node) -> kind of the instruction
    edges = {}
    for node, instrs in instructions.items():
        for instruction in instrs:
            for ref in refs(instruction):
                edges[(ref, node)] = instruction[0]
    edge_style = {BETWEEN: '', FROM: ' [color=red, style=dashed]'}
    lines = [
        f"digraph {name} {{",
        "    overlap=scale; splines=false;",
        *(f'    "{n}" {'[fillcolor=red, style=filled, fontcolor=white, fontsize="40pt"]' if n == 'X' else '[fillcolor=green, style=filled, fontcolor=white]' if n in positions else ''};' for n in instructions),
        *(f'    "{a}" -> "{b}"{edge_style[kind]};' for (a, b), kind in edges.items()),
        "}",
    ]
    return "\n".join(lines)


def render(out="graph.svg", engine="neato"):
    dot = Path(out).with_suffix(".dot")
    dot.write_text(to_dot(), encoding="utf-8")
    subprocess.run([engine, "-Tsvg", dot, "-o", out], check=True, timeout=60)


def find_alias(name: str) -> str:
    """Follows merged aliases to the location that stands for name now."""
    while name in alias_of:
        name = alias_of[name]
    return name


def record_step():
    """Remembers which locations of the input are known after a step, for render_steps."""
    steps.append({name for name in all_names if find_alias(name) in positions})


def graph_layout(edges: set[tuple[str, str, str]]) -> dict[str, tuple[float, float]]:
    """Positions (in points) of all locations, calculated only once by neato,
    so every frame of render_steps has the locations at the same place."""
    # overlap=false keeps it compact (about 2000 x 2000 pixels), overlap=scale blows it up to 30000 x 30000
    lines = ['graph G {',
             '    overlap=false; splines=false;',
             '    node [shape=circle, fontsize=7, width=0.3, fixedsize=true];',
             *(f'    "{name}";' for name in sorted(all_names)),
             *(f'    "{a}" -- "{b}";' for a, b, kind in edges),
             '}']
    plain = subprocess.run(['neato', '-Tplain'], input='\n'.join(lines),
                           capture_output=True, text=True, check=True, timeout=120).stdout
    layout = {}
    for line in plain.splitlines():
        # node <name> <x> <y> ...   (in inches, neato -n wants points)
        parts = line.split()
        if parts[0] == 'node':
            layout[parts[1].strip('"')] = (float(parts[2]) * 72, float(parts[3]) * 72)
    return layout


def render_steps(edges: set[tuple[str, str, str]], out_dir: str = 'frames', gif: str = 'steps.gif', seconds: int = 3):
    """One png per step with the locations that became known in it, and a gif of all of them.

    red: new in this step, green: known before, grey: unknown
    orange: from-instructions found by find_shifted_betweens, thick in the step they were found
    """
    layout = graph_layout(edges)
    frames_dir = Path(out_dir)
    frames_dir.mkdir(exist_ok=True)
    for old in frames_dir.glob('step_*.png'):
        old.unlink()

    pngs = []
    known_before = set()
    for step, known in enumerate(steps):
        new = known - known_before
        new_shifted = [(q, t) for q, t, found_in in shifted_edges if found_in == step]
        if step > 0 and not new and not new_shifted:
            continue        # e.g. the last round, it only finds out that nothing changes anymore
        lines = [f'digraph step{step} {{',
                 '    splines=false; labelloc=t; fontsize=40;',
                 f'    label="step {step}: {len(new)} new, {len(known)} of {len(all_names)} known, '
                 f'{len(new_shifted)} shifted betweens";',
                 '    node [shape=circle, fontsize=7, width=0.3, fixedsize=true, style=filled];',
                 '    edge [color=gray70, arrowsize=0.3];']
        for name, (x, y) in layout.items():
            color = 'red' if name in new else 'palegreen' if name in known else 'lightgrey'
            bigger = ', width=0.6, fontsize=16' if name == 'X' else ''
            lines.append(f'    "{name}" [pos="{x},{y}!", fillcolor={color}{bigger}];')
        for a, b, kind in edges:
            style = ' [style=dashed, color=steelblue]' if kind == FROM else ''
            lines.append(f'    "{a}" -> "{b}"{style};')
        # shifted betweens of this and earlier steps (earlier frames may be skipped, so <)
        for q, t, found_in in shifted_edges:
            if found_in < step:
                lines.append(f'    "{q}" -> "{t}" [color=orange, penwidth=3, arrowsize=0.8];')
            elif found_in == step:
                lines.append(f'    "{q}" -> "{t}" [color=darkorange, penwidth=8, arrowsize=1.5];')
        lines.append('}')
        png = frames_dir / f'step_{step:02}.png'
        # -n: use the given positions, no new layout
        subprocess.run(['neato', '-n', '-Tpng', '-o', str(png)], input='\n'.join(lines),
                       text=True, check=True, timeout=120)
        pngs.append(png)
        known_before = known

    images = [Image.open(png) for png in pngs]
    images[0].save(gif, save_all=True, append_images=images[1:], duration=seconds * 1000, loop=0)


def resolve(what: str, resolving: set[str] = None) -> tuple[int, int]:
    """Position of what from its own instructions, raises KeyError if it can not be resolved.

    resolving: locations further up the recursion, coming back to one of them is a cycle
    (e.g. A from B and B from A) and gives no position.
    """
    if what in positions:
        return positions[what]
    if resolving is None:
        resolving = set()
    if what in resolving:
        raise KeyError(what)
    resolving.add(what)

    # .get: locations without instructions of their own are not in the dict
    for kind, operands in instructions.get(what, set()):
        try:
            if kind == AT:
                set_position(what, operands)
            elif kind == BETWEEN:
                a, b = operands
                set_position(what, midpoint(resolve(a, resolving), resolve(b, resolving)))
            elif kind == FROM:
                other, (dx, dy) = operands
                po = resolve(other, resolving)
                set_position(what, (po[0] + dx, po[1] + dy))
        except KeyError:
            continue        # not resolvable this way, maybe with the next instruction

    resolving.discard(what)
    return positions[what]


def simplify_multi_between(what: str) -> list[tuple[str, str]]:
    """Finds aliases in the between-instructions of one location.

    A is between O and P  and  A is between P and Q  ->  O + P = P + Q  ->  O = Q
    (exact only if both sums are even, // 2 may round).
    Returns pairs (duplicate, other) with other being a known location (instructions or position), if possible.
    """
    aliases = []
    # instructions[what] is a set, so the very same between can not be there twice
    partners = [operands for kind, operands in instructions[what] if kind == BETWEEN]
    for a, b in combinations(partners, 2):
        same = a & b
        if len(same) != 1:      # no common partner
            continue
        duplicate, other = sorted((a | b) - same)
        if other not in instructions and other not in positions:
            duplicate, other = other, duplicate
        aliases.append((duplicate, other))
    return aliases


def find_aliases() -> list[tuple[str, str]]:
    """Finds aliases among the instructions of all locations.

    A is +1,+2 from O     and  B is +1,+2 from O     ->  A = B
    A is between O and P  and  B is between P and O  ->  A = B
    (exact, the very same calculation, even the rounding of // 2)
    Returns pairs (duplicate, other).
    """
    aliases = []
    first_seen = {}     # instruction -> first location with this instruction
    for what, instrs in instructions.items():
        for instruction in instrs:
            if instruction in first_seen:
                aliases.append((what, first_seen[instruction]))
            else:
                first_seen[instruction] = what
    return aliases


def find_shifted_betweens() -> list[tuple[str, tuple]]:
    """Finds two betweens whose partners are linked pairwise by froms (see notes.txt).

    Q is between R and K,  R' = R + dR,  K' = K + dK  (from, in either direction),
    T is between R' and K'  ->  T = (R + K + dR + dK) // 2 = Q + (dR + dK) / 2
    (exact if dR + dK is even in both coordinates, the rounding of Q and T is the same then)
    Returns pairs (T, new instruction 'T is (dR + dK) / 2 from Q').
    """
    # location -> [(other end, offset from location to other end)], froms in both directions
    from_links = {}
    for what, instrs in instructions.items():
        for kind, operands in instrs:
            if kind == FROM:
                other, (dx, dy) = operands
                from_links.setdefault(other, []).append((what, (dx, dy)))     # what = other + d
                from_links.setdefault(what, []).append((other, (-dx, -dy)))   # other = what - d
    # partners of a between -> locations with this between
    between_owners = {}
    for what, instrs in instructions.items():
        for kind, operands in instrs:
            if kind == BETWEEN:
                between_owners.setdefault(operands, set()).add(what)

    found = []
    for q, instrs in instructions.items():
        for kind, operands in instrs:
            if kind != BETWEEN:
                continue
            r, k = operands
            for (r_end, dr), (k_end, dk) in product(from_links.get(r, []), from_links.get(k, [])):
                if r_end == k_end:
                    continue
                sx, sy = dr[0] + dk[0], dr[1] + dk[1]
                if sx % 2 or sy % 2:
                    # odd: T is only known +-1, no exact instruction
                    continue
                for t in between_owners.get(frozenset((r_end, k_end)), set()):
                    # the pattern is symmetric (Q is found from T as well), one direction is enough
                    if q < t:
                        found.append((t, (FROM, (q, (sx // 2, sy // 2)))))
    return found


def merge_alias(duplicate: str, other: str, keep: str):
    """Merges location duplicate into other, keep stays reachable as '+0,+0 from other'."""
    if duplicate in instructions:
        # a set: an instruction both had ends up only once
        instructions.setdefault(other, set()).update(instructions.pop(duplicate))
    if duplicate in positions:
        set_position(other, positions.pop(duplicate))
    rename(duplicate, other)
    if other in instructions:
        # 'other is +0,+0 from other' says nothing
        instructions[other].discard((FROM, (other, (0, 0))))
        if not instructions[other]:
            del instructions[other]
    if duplicate == keep:
        instructions[keep] = {(FROM, (other, (0, 0)))}
    else:
        alias_of[duplicate] = other     # keep stays a location of its own


def renamed(instruction: tuple, old: str, new: str) -> tuple:
    kind, operands = instruction
    if kind == BETWEEN and old in operands:
        partners = operands - {old} | {new}
        if len(partners) == 1:
            # between new and new -> (new + new) // 2 == new
            return FROM, (new, (0, 0))
        return BETWEEN, partners
    if kind == FROM and operands[0] == old:
        return FROM, (new, operands[1])
    return instruction


def rename(old: str, new: str):
    """Replaces every reference to location old by new in all instructions."""
    for what, instrs in instructions.items():
        instructions[what] = {renamed(instruction, old, new) for instruction in instrs}


def set_position(what: str, position: tuple[int, int]):
    """Stores a position, a different one for an already known location is a contradiction."""
    assert what not in positions or positions[what] == position, f'{what}: {positions[what]} != {position}'
    # if what not in positions:
    #     print(f'setting position of {what} to {position}')
    positions[what] = position


def drop_instruction(what: str, instruction: tuple):
    """Removes a used up instruction, and the location itself once nothing is left."""
    instructions[what].remove(instruction)
    if not instructions[what]:
        del instructions[what]


def simplify_instructions(keep: str = 'X'):
    print(len(instructions))
    # list(...): keys are added and removed while looping
    for what in list(instructions):
        # loop over a copy, we remove from instructions[what] inside the loop
        for instruction in [i for i in instructions[what] if i[0] == AT]:
            set_position(what, instruction[1])
            drop_instruction(what, instruction)
    print(len(instructions))
    record_step()

    generated = set()     # instructions added by find_shifted_betweens, never add them twice
    changed = True
    while changed:
        changed = False

        for what in list(instructions):
            # calculate known from instruction into positions and remove them
            for instruction in [i for i in instructions[what] if i[0] == FROM]:
                other, (dx, dy) = instruction[1]
                try:
                    po = resolve(other)
                except KeyError:
                    # other was not found
                    continue
                set_position(what, (po[0] + dx, po[1] + dy))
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
        for duplicate, other in find_aliases():
            # one merge per name and round, names may be gone after an earlier merge
            if duplicate in merged_away or other in merged_away:
                continue
            merge_alias(duplicate, other, keep)
            merged_away.add(duplicate)
            changed = True

        for t, instruction in find_shifted_betweens():
            q = instruction[1][0]
            if (t, instruction) in generated or (t in positions and q in positions):
                continue        # already added once (maybe used up since), or nothing to gain
            print(f'shifted between: {t} is {to_text(instruction)}')
            instructions.setdefault(t, set()).add(instruction)
            generated.add((t, instruction))
            shifted_edges.append((q, t, len(steps)))     # len(steps): the step this round will be recorded as
            changed = True

        for what in list(instructions):
            # calculate known betweens if what is unknown or what is known and one of the between
            # operands is unknown
            for instruction in [i for i in instructions[what] if i[0] == BETWEEN]:
                a, b = instruction[1]
                known = [x for x in (a, b) if x in positions]
                if len(known) == 2:
                    # both known -> calculate position
                    set_position(what, midpoint(positions[a], positions[b]))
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
            for instruction in [i for i in instructions[what] if i[0] == FROM]:
                other, (dx, dy) = instruction[1]
                set_position(other, (positions[what][0] - dx, positions[what][1] - dy))
                drop_instruction(what, instruction)
                changed = True

        print(len(instructions))
        record_step()


RENDER_STEPS = True

instructions, positions = dict(), dict()
with open('./input.txt') as f:
    while line := f.readline().rstrip():
        what, instr = line.split(' is ')
        instructions.setdefault(what, set()).add(parse(instr))

# for render_steps: the graph as given in the input, and what happened to it step by step
all_names = set(instructions) | {ref for instrs in instructions.values() for i in instrs for ref in refs(i)}
input_edges = {(ref, what, i[0]) for what, instrs in instructions.items() for i in instrs for ref in refs(i)}
alias_of = {}       # merged away location -> location it was merged into
steps = []          # known locations of the input after each step
shifted_edges = []  # (q, t, step) for every from-instruction added by find_shifted_betweens

simplify_instructions()
shovel = resolve('SHOVEL')
print(f'part 1: {shovel[0]},{shovel[1]}')
assert shovel == (14615,12431)

# remove_unconnected()
# render(out='graph.svg', engine='neato')
x = positions.get('X')
print(f'part 2: {x[0]},{x[1]}')
assert x == (13231,15187)
if RENDER_STEPS:
    render_steps(input_edges)
print(datetime.datetime.now() - begin_time)
