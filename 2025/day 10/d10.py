import datetime
import math
from collections import deque
from fractions import Fraction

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


def min_presses(jolts, buttons):
    """
    Returns the minimal number of button presses so that every counter reaches its jolt value, or None.

    The presses x_j of all buttons solve A x = jolts (A[i][j] = 1 if button j increases counter i).
    After the RREF every pivot variable is determined by the free variables, so only the free ones are searched.
    """
    n = len(buttons)
    augmented = [[1 if i in btn else 0 for btn in buttons] + [jolts[i]] for i in range(len(jolts))]
    mat, pivot_cols = rref(augmented)

    # inconsistent row [0 ... 0 | nonzero]: no solution at all
    for row in mat:
        if all(row[j] == 0 for j in range(n)) and row[n] != 0:
            return None

    free_cols = [j for j in range(n) if j not in pivot_cols]

    # a button can be pressed at most as often as its smallest counter allows
    max_clicks = [min(jolts[i] for i in btn) for btn in buttons]

    # pivot rows in integers:  denom * x_pivot = rhs - sum(coef * x_free)
    pivot_rows = []
    for r in range(len(pivot_cols)):
        row = mat[r]
        denom = math.lcm(*(row[c].denominator for c in free_cols + [n]))
        pivot_rows.append((denom, int(row[n] * denom), [int(row[f] * denom) for f in free_cols]))

    best = math.inf

    def search(free_values, free_sum):
        nonlocal best
        if len(free_values) == len(free_cols):
            total = free_sum
            for denom, rhs, coefs in pivot_rows:
                value = rhs - sum(c * v for c, v in zip(coefs, free_values))
                # pivot variable must be a non-negative integer
                if value < 0 or value % denom:
                    return
                total += value // denom
                if total >= best:
                    return
            best = total
            return

        for clicks in range(max_clicks[free_cols[len(free_values)]] + 1):
            if free_sum + clicks >= best:
                break   # more clicks can only get worse
            free_values.append(clicks)
            search(free_values, free_sum + clicks)
            free_values.pop()

    search([], 0)
    return best if best < math.inf else None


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
        c = min_presses(jolts, buttons)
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
