import datetime
from collections import deque, Counter

begin_time = datetime.datetime.now()

def count_steps(waypoints, prg) -> int:
    steps = 0
    while prg:
        # current color left in prg? (max steps)
        if prg[waypoints[0]]:
            col_count = prg[waypoints[0]]
            steps += (col_count * len(waypoints))
            del prg[waypoints[0]]
            continue

        # need new color, start rotating right since this is the longest way
        rot_steps = len(waypoints) - 1
        waypoints.rotate()
        while not prg[waypoints[0]]:
            rot_steps -= 1
            waypoints.rotate()

        # only rotate there, rest occurrences of the color is handled next loop
        prg[waypoints[0]] -= 1
        if prg[waypoints[0]] == 0:
            del prg[waypoints[0]]
        steps += rot_steps

    return steps

with open('./input.txt') as f:
    prg = Counter(f.readline().rstrip())

# print(count_steps(deque('roygbv'), Counter('rybryb')))
part2 = count_steps(deque('roygbv'), Counter(prg))
print(part2)
assert part2 in [5851]
print(datetime.datetime.now() - begin_time)
