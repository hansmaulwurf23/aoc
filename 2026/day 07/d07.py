import datetime
import re
from collections import defaultdict
from itertools import product, combinations

begin_time = datetime.datetime.now()


def resolve(what: str) -> tuple[int, int]:
    if what in positions:
        return positions[what]

    for instruction in instructions[what]:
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
            po = resolve(other)
            relx, rely = map(int, p.split(','))
            assert what not in positions or positions[what] == (relx + po[0], rely + po[1])
            positions[what] = (relx + po[0], rely + po[1])
        else:
            raise ValueError(f'unknown instruction {instruction}')

    return positions[what]

def between(instruction: str) -> set[str]:
    return set(instruction.replace('between ', '').split(' and '))


def simplify_multi_between(what: str) -> list[tuple[str, str]]:
    """Finds aliases in the between-instructions of one location.

    A is between O and P  and  A is between P and Q  ->  O + P = P + Q  ->  O = Q
    (exact only if both sums are even, // 2 may round).
    Returns pairs (duplicate, other) with other being a known location (instructions or position), if possible.
    """
    aliases = []
    partners = [between(i) for i in instructions[what] if i.startswith('between')]
    for a, b in combinations(partners, 2):
        same = a & b
        if len(same) != 1:      # no common partner, or the very same instruction twice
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


def simplify_instructions(keep: str = 'X'):
    print(len(instructions))
    # list(...): keys are added and removed while looping
    for what in list(instructions):
        # loop over a copy, we remove from instructions[what] inside the loop
        for instruction in [i for i in instructions[what] if i.startswith('at')]:
            x, y = map(int, instruction.replace('at ', '').split(','))
            positions[what] = (x, y)
            instructions[what].remove(instruction)
            if not instructions[what]:
                del instructions[what]

    print(len(instructions))
    for what in list(instructions):
        if what not in instructions:        # already merged away as a duplicate
            continue
        for duplicate, other in simplify_multi_between(what):
            # print(f'alias: {duplicate} = {other} (from {what})')
            # only merge what exists, so no empty entries are created in the defaultdict
            if duplicate in instructions:
                instructions[other].extend(instructions.pop(duplicate))
            if duplicate in positions:
                assert other not in positions or positions[other] == positions[duplicate]
                positions[other] = positions.pop(duplicate)
            rename(duplicate, other)
            if duplicate == keep:
                instructions[keep] = ['+0,+0 from ' + other]

    print(len(instructions))



instructions, positions = defaultdict(list), dict()
with open('./input.txt') as f:
    while line := f.readline().rstrip():
        what, instr = line.split(' is ')
        instructions[what].append(instr)
simplify_instructions()
shovel = resolve('SHOVEL')
print(f'part 1: {shovel[0]},{shovel[1]}')
assert shovel == (14615,12431)

resolve('X')
# resolve rest of the labels and store the 'entry point' of X
# for what, instr in [(i, instr) for i, instr in instructions.items() if i not in positions]:
#     if 'X' in ' '.join(instr):
#         print(what, instr)
#         start = what
#     try:
#         resolve(what)
#     except KeyError:
#         continue


# print(plot_labels(positions))
print(datetime.datetime.now() - begin_time)
