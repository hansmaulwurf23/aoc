import datetime
from collections import defaultdict

from aopython import min_max_2d
from showgrid import plot_labels

begin_time = datetime.datetime.now()

def plot_positions():
    rev = {v: k for k, v in positions.items()}

    minx, maxx, miny, maxy = min_max_2d(positions.values())

    print(f' X-RANGE {maxx - minx} Y-RANGE {maxy - miny}')

    with open('./plot.txt', 'w') as f:
        skipx = 0
        for y in range(miny, maxy+1):
            for x in range(minx, maxx+1):
                if skipx:
                    skipx -= 1
                    continue
                if (x,y) not in rev:
                    # print(' ', end='')
                    f.write(' ')
                else:
                    what = rev[(x,y)]
                    skipx = len(what) - 1
                    # print(what, end='')
                    f.write(what)
            f.write('\n')


def resolve(what: str) -> tuple[int, int]:
    if what in positions:
        return positions[what]

    for instruction in instructions[what]:
        if instruction.startswith('at'):
            x,y = map(int, instruction.replace('at ', '').split(','))
            positions[what] = (x,y)
        elif instruction.startswith('between'):
            a, b = instruction.replace('between ', '').split(' and ')
            pa, pb = resolve(a), resolve(b)
            positions[what] = ((pa[0] + pb[0]) // 2, (pa[1] + pb[1]) // 2)
        elif 'from' in instruction:
            p, other = instruction.split(' from ')
            po = resolve(other)
            relx, rely = map(int, p.split(','))
            positions[what] = (relx + po[0], rely + po[1])
        else:
            raise ValueError(f'unknown instruction {instruction}')

    return positions[what]


instructions, positions = defaultdict(list), dict()
with open('./input.txt') as f:
    while line := f.readline().rstrip():
        what, instr = line.split(' is ')
        instructions[what].append(instr)

shovel = resolve('SHOVEL')
print(f'part 1: {shovel[0]},{shovel[1]}')
assert shovel == (14615,12431)

# resolve rest of the labels
for what, instr in [(i, instr) for i, instr in instructions.items() if i not in positions]:
    if 'X' in ' '.join(instr):
        print(what, instr)
    try:
        resolve(what)
    except KeyError:
        continue

# print(plot_labels(positions))
print(datetime.datetime.now() - begin_time)
