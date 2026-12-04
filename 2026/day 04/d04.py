import datetime
from aopython import chunks, all_same

begin_time = datetime.datetime.now()


def constr_min_instr(pattern) -> int:
    code = pattern.strip('?')
    for length in range(1, len(code)):
        parts = chunks(code, length, '?')
        if all(all_same(column, ignore='?') for column in zip(*parts)):
            return length

    return max(1, len(code))


part1 = 0
one_code = []
with open('./input.txt') as f:
    while pattern := f.readline().rstrip():
        one_code.append(pattern)
        part1 += constr_min_instr(pattern)

part2 = constr_min_instr(''.join(one_code))

print(f'part 1: {part1}')
print(f'part 2: {part2}')
assert part1 in [8117]
assert part2 in [1898]
print(datetime.datetime.now() - begin_time)
