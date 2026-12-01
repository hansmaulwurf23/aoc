import datetime
from collections import deque, defaultdict, Counter
from copy import deepcopy
from functools import reduce
from heapq import heappush, heappop
from itertools import combinations, permutations
from fractions import Fraction
from itertools import product

begin_time = datetime.datetime.now()

def part1(pattern, buttons):
    q = deque()
    q.append((set(), 0))
    seen = set()

    while q:
        cur, steps = q.popleft()

        if cur == pattern:
            return steps

        if cur in seen:
            continue
        seen.add(frozenset(cur))

        for nxtbtn in buttons:
            q.append((cur ^ nxtbtn, steps + 1))

    return None

def tght(lst):
    return f'({str(len(lst))}) ' + ' '.join(map(str, lst))

def pbtns(lst):
    return f'({str(len(lst))}) ' + ' | '.join(sorted([''.join(map(str, l)) for l in [list(l) for l in lst]]))

def bfs(jolts, buttons):
    q = []
    heappush(q, (tuple(0 for _ in jolts), 0, tuple(0 for _ in jolts)))
    sbtns = sorted(buttons, key=len, reverse=True)
    seen = set()
    runs = 0

    while q:
        rest, steps, cur = heappop(q)
        runs += 1
        # print(len(q), runs, [j-c for j, c in zip(jolts, cur)])
        if cur == jolts:
            # print(f'         q {len(q)} seen {len(seen)} runs {runs}')
            return steps

        # if (steps, cur) in seen:
        #     continue

        # for nxtbtn in sbtns:
        restidxs = {i for i in range(len(rest)) if rest[i]}
        for nxtbtn in sorted(buttons, key=lambda x: sum(rest[i] for i in x & restidxs)):
            nxtjolts = tuple(c + (1 if i in nxtbtn else 0) for i, c in enumerate(cur))
            if all(j <= c for j, c in zip(nxtjolts, jolts)) and (steps + 1, nxtjolts) not in seen:
                # heappush(q, (-sum(nxtjolts), steps + 1, nxtjolts))
                heappush(q, (tuple(j-c for j, c in zip(jolts, nxtjolts)), steps + 1, nxtjolts))
                seen.add((steps + 1, nxtjolts))

    return None


def click(rest, buttons, steps):
    if sum(rest) == 0:
        return steps

    if len(buttons) == 0:
        raise BaseException("no more buttons but jolts left!")

    if len(buttons) == 1:
        clicks = None
        for jb in next(iter(buttons)):
            if clicks is None:
                clicks = rest[jb]
            elif rest[jb] != clicks:
                raise BaseException("not the same")
        return steps + clicks

    minj = min(rest)
    if minj == 0:
        for zi in [i for i, r in enumerate(rest) if r == 0]:
            # print(buttons, rest)
            buttons = [b for b in buttons if zi not in b]

    distr = Counter(reduce(lambda x, y: x + y, map(list, buttons)))
    singletons = {k for k, v in dict(distr).items() if v == 1}
    if singletons:
        for sbi, singbtn in enumerate(b for b in buttons if b & singletons):
            vals = [rest[s] for s in singletons & singbtn]
            if not all(vals[i] == vals[0] for i in range(len(vals))):
                raise BaseException("not all singletons same!")
            clicks = vals[0]

            rest = deepcopy(rest)
            # print(singletons, buttons, rest)
            rest = [r - (clicks if i in singbtn else 0) for i, r in enumerate(rest)]
            buttons = [b for b in buttons if b != singbtn]
            steps += clicks
        return click(rest, buttons, steps)

    maxclicks = {i:None for i, _ in enumerate(buttons)}
    for i, r in enumerate(rest):
        for jb, btn in enumerate(buttons):
            if i in btn and (maxclicks[jb] is None or r < maxclicks[jb]):
                maxclicks[jb] = r

    batch = defaultdict(list)
    for i, r in enumerate(rest):
        for jb, btn in ((b, btn) for b, btn in enumerate(buttons) if i in btn):
            othersum = sum(maxclicks[o] for o, other in enumerate(buttons) if o != jb and i in other)
            if othersum < r:
                batch[i].append((jb, r - othersum))

    if batch:
        maxdiff, maxi = None, None
        for i, ops in batch.items():
            valsum = sum(map(lambda o: o[1], ops))
            if maxdiff is None or valsum > maxdiff:
                maxi = i
                maxdiff = valsum
        rest = deepcopy(rest)
        clicks = 0
        for jb, val in batch[maxi]:
            clicks += val
            rest = [r - (val if i in buttons[jb] else 0) for i, r in enumerate(rest)]

        return click(rest, buttons, steps + clicks)

    jolt2btns = defaultdict(set)
    for jb, btn in enumerate(buttons):
        for j in btn:
            jolt2btns[j].add(jb)

    for ja, jb in [(a, b) for a, b in permutations(jolt2btns, 2) if len(jolt2btns[a]) == len(jolt2btns[b]) + 1 and jolt2btns[b] & jolt2btns[a] == jolt2btns[b]]:
        if rest[ja] > rest[jb]:
            clicks = rest[ja] - rest[jb]
            dab = next(iter(jolt2btns[ja] - jolt2btns[jb]))
            rest = [r - (clicks if i in buttons[dab] else 0) for i, r in enumerate(rest)]
            buttons = [btn for b, btn in enumerate(buttons) if b != dab]
            return click(rest, buttons, steps + clicks)

    print(f'  BFS!   [ {steps} ] {tght(rest)} [{pbtns(buttons)}]')
    return steps + bfs(tuple(rest), buttons)


def rref(matrix):
    """Compute RREF using Gaussian elimination (exact arithmetic)."""
    mat = [[Fraction(x) for x in row] for row in matrix]
    rows, cols = len(mat), len(mat[0])
    pivot_cols = []

    currow = 0
    for curcol in range(cols):
        if currow >= rows:
            break

        # Find pivot
        pivot = next((r for r in range(currow, rows) if mat[r][curcol] != 0), None)

        if pivot is None:
            continue

        # Swap pivot row to current top row
        mat[currow], mat[pivot] = mat[pivot], mat[currow]

        # Normalize to pivot == 1
        pivot_val = mat[currow][curcol]
        mat[currow] = [x / pivot_val for x in mat[currow]]

        # Eliminate
        for row in [r for r in range(rows) if r != currow and mat[r][curcol] != 0]:
            mat[row] = [mat[row][col] - mat[row][curcol] * mat[currow][col] for col in range(cols)]

        pivot_cols.append(curcol)
        currow += 1

    return mat, pivot_cols


def solve_positive_integer_gaussian(A, b, search_range=range(0, 20)):
    """
    Solve A x = b for positive integer x using Gaussian elimination.

    Parameters:
        A (list[list[int]]): m x n matrix
        b (list[int]): RHS vector
        search_range (range): integer range for free variables

    Returns:
        list[list[int]]: list of positive integer solutions
    """

    m, n = len(A), len(A[0])
    augmented = [A[i] + [b[i]] for i in range(m)]

    rref_mat, pivot_cols = rref(augmented)
    free_cols = [i for i in range(n) if i not in pivot_cols]

    # Detect inconsistent rows: [0 ... 0 | nonzero]
    for row in rref_mat:
        if all(row[j] == 0 for j in range(n)) and row[-1] != 0:
            return []  # No solutions

    # Particular solution (free vars = 0)
    x0 = [Fraction(0)] * n
    for r, c in enumerate(pivot_cols):
        x0[c] = rref_mat[r][-1]

    # Direction vectors for free variables
    directions = []
    for free_col in free_cols:
        v = [Fraction(0)] * n
        v[free_col] = 1
        for r, c in enumerate(pivot_cols):
            v[c] = -rref_mat[r][free_col]
        directions.append(v)

    solutions = []

    # Search integer combinations of free parameters
    for params in product(search_range, repeat=len(directions)):
        x = x0[:]
        for t, v in zip(params, directions):
            x = [xi + t * vi for xi, vi in zip(x, v)]

        # Check positive integers
        if all(xi >= 0 and xi.denominator == 1 for xi in x):
            solutions.append([int(xi) for xi in x])

    return solutions


def gauss(rest, buttons):
    results = []
    subsetrange = range(min(len(buttons), len(rest)), len(buttons) + 1)
    retry_range = range(1, max(rest) + 1)
    for subsetlen in subsetrange:
        # FIXME sorted in var?
        for subset in combinations(sorted(buttons, key=len, reverse=True), subsetlen):
            # jolts realizable?
            if len(reduce(lambda x, y: x | y, subset)) < len(jolts):
                continue

            coeff = [[0 for _ in subset] for _ in rest]

            for (e, b) in ((e, b) for e, btn in enumerate(subset) for b in btn):
                coeff[b][e] = 1

            r = [r for r in solve_positive_integer_gaussian(coeff, rest) if any(x for x in r)]
            if r:
                results.extend(r)
            else:
                # print(f'my big fat greek extra turn {tght(rest), pbtns(buttons)}')
                r = [r for r in solve_positive_integer_gaussian(coeff, rest, retry_range) if any(x for x in r)]
                if r:
                    results.extend(r)


    if results:
        return min(sum(r) for r in results)
    else:
        return None


presses = 0
jpresses = 0
idx = 0
yays = 0
with open('./input.txt') as f:
    while line := f.readline().rstrip():
        pattern, *buttons, jolts = line.split(' ')
        pattern = set(i for i, c in enumerate(pattern[1:-1]) if c == '#')
        buttons = list(set(map(int, button.strip()[1:-1].split(','))) for button in buttons)
        jolts = tuple(map(int, jolts.strip()[1:-1].split(',')))

        # print(jolts, pattern, buttons, idx+1)
        presses += part1(pattern, buttons)
        # c = click(jolts, buttons, 0)
        c = gauss(jolts, buttons)
        if c:
            yays += 1
            print(f'YAY ({idx})! [ {c} ] {tght(jolts)} [{pbtns(buttons)}]')
            jpresses += c
        else:
            print(f'NAY ({idx})! [ ??? ] {tght(jolts)} [{pbtns(buttons)}]')

        idx += 1

print(f'Part 1: {presses}')
print(f'Part 2: {jpresses}')
assert jpresses in (15489,)
print(datetime.datetime.now() - begin_time)
