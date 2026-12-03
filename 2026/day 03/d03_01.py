import datetime
from itertools import pairwise, combinations

begin_time = datetime.datetime.now()

trees = set()
with open('./input.txt') as f:
    lines = list(map(lambda l: l.rstrip(), f.readlines()))
    DIMX, DIMY = len(lines[0]), len(lines)
    # helper stores ordered x's for each row in forrest
    rows = [[] for _ in range(DIMY)]
    for x, y, c in [(x, y, c) for y, l in enumerate(lines) for x, c in enumerate(l) if c != '.']:
        trees.add((x, y))
        rows[y].append(x)

squares = 0
for y, row in enumerate(rows):
    # in every row, calc every possible side length of the square and check for the lower corners
    for x, o in combinations(row, 2):
        l = o - x
        if ((x, y + l) in trees) and ((x + l, y + l) in trees):
            squares += 1

print(squares)
assert squares in [411]
print(datetime.datetime.now() - begin_time)
