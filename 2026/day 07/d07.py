import datetime
import re
from itertools import product, combinations

begin_time = datetime.datetime.now()


def resolve(what: str) -> tuple[int, int]:
    if what in positions:
        return positions[what]

    # .get: locations without instructions of their own are not in the dict
    for instruction in instructions.get(what, []):
        if instruction.startswith('at'):
            x,y = map(int, instruction.replace('at ', '').split(','))
            assert what not in positions or positions[what] == (x, y)
            positions[what] = (x,y)
        elif instruction.startswith('between'):
            a, b = instruction.replace('between ', '').split(' and ')
            pa, pb = resolve(a), resolve(b)
            assert what not in positions or positions[what] == ((pa[0] + pb[0]) // 2, (pa[1] + pb[1]) // 2)
            positions[what] = ((pa[0] + pb[0]) // 2, (pa[1] + pb[1]) // 2)
        elif 'from' in instruction:
            p, other = instruction.split(' from ')
            relx, rely = map(int, p.split(','))
            po = resolve(other)
            assert what not in positions or positions[what] == (relx + po[0], rely + po[1])
            positions[what] = (relx + po[0], rely + po[1])
        else:
            raise ValueError(f'unknown instruction {instruction}')

    return positions[what]


def infer(what: str):
    if what in positions:
        return positions[what]

    for instruction in instructions.get(what, []):
        if instruction.startswith('between'):
            a, b = instruction.replace('between ', '').split(' and ')
            known = [x for x in (a, b) if x in positions]
            if len(known) == 2:
                # both known -> calculate position
                pa, pb = positions[a], positions[b]
                set_position(what, ((pa[0] + pb[0]) // 2, (pa[1] + pb[1]) // 2))
            elif len(known) == 1:
                # what and one is known -> calc other
                pknown, pwhat = positions[known[0]], positions[what]
                unknown = a if known[0] == b else b
                # what = (a + b) // 2 -> a = 2 * what - b
                set_position(unknown, (2 * pwhat[0] - pknown[0], 2 * pwhat[1] - pknown[1]))
            else:
                infer(a)
                infer(b)
                infer(what)
            drop_instruction(what, instruction)
        elif 'from' in instruction:
            p, other = instruction.split(' from ')
            if other not in positions:
                infer(other)
            if other in positions:
                po = positions[other]
                relx, rely = map(int, p.split(','))
                positions[what] = (relx + po[0], rely + po[1])

    if what not in positions:
        in_operands = {n: op_instrs for n, instrs in instructions.items() if (op_instrs := [i for i in instrs if what in i])}
        print(in_operands)

    return positions[what]


def between(instruction: str) -> set[str]:
    return set(instruction.replace('between ', '').split(' and '))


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
        if between(instruction) in [between(u) for u in unique]:
            drop_instruction(what, instruction)     # the very same instruction again (maybe swapped)
        else:
            unique.append(instruction)
    for ai, bi in combinations(unique, 2):
        a, b = between(ai), between(bi)
        same = a & b
        if len(same) != 1:      # no common partner
            continue
        duplicate, other = sorted((a | b) - same)
        if other not in instructions and other not in positions:
            duplicate, other = other, duplicate
        aliases.append((duplicate, other))
    return aliases


def rename(old: str, new: str):
    """Replaces every reference to location old by new in all instructions."""
    pattern = re.compile(rf'\b{old}\b')
    for what, instrs in instructions.items():
        instructions[what] = [pattern.sub(new, instruction) for instruction in instrs]


def set_position(what: str, position: tuple[int, int]):
    """Stores a position, a different one for an already known location is a contradiction."""
    assert what not in positions or positions[what] == position, f'{what}: {positions[what]} != {position}'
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
            x, y = map(int, instruction.replace('at ', '').split(','))
            set_position(what, (x, y))
            drop_instruction(what, instruction)
    print(len(instructions))

    changed = True
    while changed:
        changed = False

        for what in list(instructions):
            # calculate known from instruction into positions and remove them
            for instruction in [i for i in instructions[what] if 'from' in i]:
                p, other = instruction.split(' from ')
                try:
                    po = resolve(other)
                except KeyError:
                    # other was not found
                    continue
                relx, rely = map(int, p.split(','))
                set_position(what, (relx + po[0], rely + po[1]))
                drop_instruction(what, instruction)
                changed = True

        for what in list(instructions):
            # remove inferred aliases if multiple betweens mean the same node with different name
            if what not in instructions:        # already merged away as a duplicate
                continue
            for duplicate, other in simplify_multi_between(what):
                if duplicate in instructions:
                    instructions.setdefault(other, []).extend(instructions.pop(duplicate))
                if duplicate in positions:
                    set_position(other, positions.pop(duplicate))
                rename(duplicate, other)
                if duplicate == keep:
                    instructions[keep] = ['+0,+0 from ' + other]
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
                p, other = instruction.split(' from ')
                relx, rely = map(int, p.split(','))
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

print(infer('X'))
print(datetime.datetime.now() - begin_time)
