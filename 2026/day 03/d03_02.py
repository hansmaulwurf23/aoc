import datetime
from itertools import combinations

from aopython import vector, vector_ortho, vector_add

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

squares = set()
for p1, p2 in combinations(trees, 2):
    # p2 must be right of p1
    if p1[0] > p2[0]:
        p1, p2 = p2, p1
    delta = tuple(vector(p1, p2))
    delta_o = tuple(vector_ortho(delta))

    p3 = tuple(vector_add(p1, delta_o))
    p4 = tuple(vector_add(p2, delta_o))
    # print(p1, p2, p3, p4)
    if (p3 in trees) and (p4 in trees):
        squares.add(frozenset({p1, p2, p3, p4}))


print(len(squares))
print(datetime.datetime.now() - begin_time)
