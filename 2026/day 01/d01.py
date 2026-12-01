import datetime
from collections import defaultdict
from math import prod

begin_time = datetime.datetime.now()

cntr = defaultdict(int)
with open('./input.txt') as f:
    for l in [int(l) for l in f.readlines()]:
        cntr[l] += 1

by_freq = sorted(cntr.items(), key=lambda x: x[1])  # least common first
part1 = prod(i for i, count in by_freq[-3:])
part2 = prod(i for i, count in by_freq[:3])

print(part1, part2)
assert part1 in [281965740]
assert part2 in [143638748]
print(datetime.datetime.now() - begin_time)
