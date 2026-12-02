import datetime
from collections import deque

begin_time = datetime.datetime.now()

def count_steps(waypoints, prg) -> int:
    steps = 0
    while prg:
        next_color = prg.popleft()
        while True:
            steps += 1
            waypoints.rotate(-1)
            if next_color == waypoints[0]:
                break
    return steps

with open('./input.txt') as f:
    prg = deque(f.readline().rstrip())

part1 = count_steps(deque('roygbv'), prg)
print(part1)
assert part1 in [3527]
print(datetime.datetime.now() - begin_time)
