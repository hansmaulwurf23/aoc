import datetime
from itertools import product

begin_time = datetime.datetime.now()
MAX_RUNS = 3
MAX_VALUE = 9999


def parse_ops(buttons) -> list:
    ops = []
    for button in buttons:
        label = button[1:-1]
        if label == 'bksp':
            ops.append(lambda x: x // 10)
        elif label == 'oct':
            ops.append(lambda x: int(format(x, 'o')))
        elif label.startswith('*'):
            factor = int(label[1:])
            ops.append(lambda x, factor=factor: x * factor)
        elif label.startswith('/'):
            divisor = int(label[1:])
            ops.append(lambda x, divisor=divisor: x // divisor)
        elif '->' in label:
            old, new = label.split('->')
            ops.append(lambda x, old=old, new=new: int(str(x).replace(old, new)))
        elif label.isdigit():
            ops.append(lambda x, digits=label: int(str(x) + digits))
        else:
            raise ValueError(f'unknown button {button}')
    return ops


def run_ops(val, ops, presses) -> set[int]:
    if presses == MAX_RUNS: return {val}
    numbers = {val}
    for op in ops:
        numbers |= run_ops(op(val), ops, presses + 1)
    return numbers


def run_ops2(ops) -> set[int]:
    numbers = {0}       # everything reached so far
    frontier = {0}      # only the numbers that are new since the last run
    while frontier:
        new_numbers = {val for op, number in product(ops, frontier) if (val := op(number)) <= MAX_VALUE}
        # difference first: keep only numbers we have not seen yet ...
        frontier = new_numbers - numbers
        # ... then union: add them to everything we know
        numbers |= frontier
    return numbers


with open('./input.txt') as f:
    while line := f.readline().rstrip():
        buttons = line.split(' ')

ops = parse_ops(buttons)
part1 = sum(run_ops(0, ops, 0))
print(f'part 1: {part1}')
assert part1 in [21013, 4268]
part2 = sum(run_ops2(ops))
print(f'part 2: {part2}')
assert part2 in [39895704, 35332647]
print(datetime.datetime.now() - begin_time)
