import math
from itertools import zip_longest
import resource


def set_max_memory_usage(in_gb: int):
    limit = in_gb * 1024**3
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))


def min_max(values):
    lo, hi = None, None
    for v in values:
        if lo is None or lo > v: lo = v
        if hi is None or hi < v: hi = v

    return lo, hi


def min_max_2d(coords):
    """
    Calculates the min and max of every dimension in 2D
    :param coords: iterable holding [x, y] (or vice versa)
    :return: min_x, max_x, min_y, max_y (or vice versa, as u map)
    """
    fx, tx, fy, ty = [None] * 4
    for c in coords:
        if tx is None or c[0] > tx:
            tx = c[0]
        if fx is None or c[0] < fx:
            fx = c[0]
        if ty is None or c[1] > ty:
            ty = c[1]
        if fy is None or c[1] < fy:
            fy = c[1]

    return fx, tx, fy, ty

def print_grid(grid, sep_below=False):
    print('\n'.join([''.join(line) for line in grid]))
    if sep_below:
        print('='*80)

def manhattan_distance(source, target=None):
    """
    calculates the manhattan distance of the given coords to the center of the dimensions
    :param source: n-dimensional iterable holding the coordinates
    :params target: optional n-dimensional iterable holding the target coordinates
    :return: manhattan distance to the center of the coordinate system
    """
    if target is None:
        target = [0] * len(source)

    return sum([abs(s - t) for s, t in zip(source, target)])


def merge_intervals(intervals):
    """
    Merges a list/set of intervals (that is tuples with (start, stop) (both included)).
    Returns a list of overlap free sorted intervals.
    Note that this intervals will be merged: (1, 6), (7, 9) since aoc is integer semantics only.
    """
    res = []
    for r in sorted(intervals):
        if len(res):
            p = res[-1]
            if r[0] - 1 <= p[1]:
                res[-1] = (p[0], max(p[1], r[1]))
            else:
                res.append(r)
        else:
            res.append(r)

    return res


def intersect_intervals(a, b):
    """
    Returns the intersection of two intervals (that is tuples with (start, stop) (both included)),
    or None if they do not overlap.
    Use math.inf / -math.inf for open ends, e.g. (5, math.inf) for all values >= 5.
    """
    start, stop = max(a[0], b[0]), min(a[1], b[1])
    return (start, stop) if start <= stop else None


def range_in_range(a, b):
    return a.start in b and a.stop - 1 in b


def merge_ranges(ranges: list):
    """
    Merges a list of ranges. Returns a list of overlapping free sorted by start ranges.
    """
    res = []
    for r in sorted(ranges, key=lambda r: r.start):
        if len(res):
            p = res[-1]
            if r.start in p:
                res[-1] = range(p.start, max(p.stop, r.stop))
            else:
                res.append(r)
        else:
            res.append(r)

    return res


def intersect_ranges(x: range, y: range):
    """
    Returns a new range that contains the intersection of the two given ranges
    """
    assert x.step == y.step == 1
    return range(max(x.start, y.start), min(x.stop, y.stop))


def abc_formula(a, b, c):
    """
    Solves a quadratic function ax^2 + bx + c = 0. Negative discriminant will return no solution (instead of complex
    solutions). Upon a == 0 the linear function is solved.
    """
    if a == 0:
        return [-c/b]

    discriminant = b * b - (4 * a * c)
    if discriminant < 0:
        return []

    sqrt_discr = pow(discriminant, .5)
    sol_1 = (-b + sqrt_discr) / (2 * a)

    if discriminant == 0:
        return [sol_1]

    sol_2 = (-b - sqrt_discr) / (2 * a)
    return list(sorted([sol_1, sol_2]))


def tuple_add(a, b):
    """
    Like vector_add but returns a tuple
    """
    return tuple([m + n for m, n in zip(a, b)])


def vector_add(a, b):
    """
    Adds two vectors
    """
    return [m + n for m, n in zip(a, b)]


def vector_mul(a, b):
    """
    Scales every dimension of vector a with the factor b
    """
    return [m * b for m in a]


def vector(from_point, to_point):
    """
    Creates a new vector from from_point to to_point
    """
    return [m - n for m, n in zip(to_point, from_point)]


def vector_inv(v):
    return [-m for m in v]


def vector_sgn(v):
    """
    Returns a new vector which holds the sign(c) for c in every dimension
    :param v: vector [c1, c2, ...]
    :return: new vector [sign(c1), sign(c2), ...]
    """
    return [sign(m) for m in v]


def vector_abs(v):
    """
    Returns a new vector with all absolute values from the given vector
    :param v: [c1, c2, ...]
    :return: [abs(c1), abs(c2), ...]
    """
    return [abs(m) for m in v]


def vector_ortho(v, counterclockwise=True):
    """
    Return the counterclockwise (or vice versa) rotated orthogonal vector
    """
    return [-v[1], v[0]]


def cmp(a, b):
    """
    Returns 1 if a > b, 0 if a == b, -1 if a < b
    """
    return (a > b) - (a < b)


def sign(a):
    return (a > 0) - (a < 0)


def ceildiv(a, b):
    return -(a // -b)


def gcd(a, b):
    while b != 0:
        (a, b) = (b, a % b)
    return a


def lcm(a, b):
    return abs(a * b) // gcd(a, b)


def last_digit(n):
    if n < 0:
        return -n % 10
    else:
        return n % 10


def bool_list_to_int(l):
    return sum(v << i for i, v in enumerate(reversed(l)))


def chunks(seq, n, fill):
    rest = -len(seq) % n
    seq = seq + fill * rest
    return [seq[i:i+n] for i in range(0, len(seq), n)]


_NOTHING = object()  # sentinel: "no value given / none seen yet"


def all_same(seq, ignore=_NOTHING):
    """True if all elements of seq are equal, not counting elements equal to ignore (e.g. a '?' wildcard).
    Stops at the first mismatch, so it is cheap on long sequences that differ early."""
    first = _NOTHING
    for x in seq:
        if x == ignore:
            continue
        if first is _NOTHING:
            first = x
        elif x != first:
            return False
    return True


def mapSum(coutings, updates):
    if not updates: return coutings

    for k, v in updates.items():
        coutings[k] += v
    return coutings


class dotdict(dict):
    """dot.notation access to dictionary attributes"""
    __getattr__ = dict.get
    __setattr__ = dict.__setitem__
    __delattr__ = dict.__delitem__


def divisors(number):
    # get factors and their counts
    factors = {}
    rest = number
    p = 2
    while p * p <= rest:
        while rest % p == 0:
            factors[p] = factors.get(p, 0) + 1
            rest //= p
        p += 1
    if rest > 1:
        factors[rest] = factors.get(rest, 0) + 1

    primes = list(factors.keys())

    # generates factors from primes[k:] subset
    def generate(k):
        if k == len(primes):
            yield 1
        else:
            rest = generate(k + 1)
            prime = primes[k]
            for factor in rest:
                prime_to_i = 1
                # prime_to_i iterates prime**i values, i being all possible exponents
                for _ in range(factors[prime] + 1):
                    yield factor * prime_to_i
                    prime_to_i *= prime

    yield from generate(0)


def divisors_sorted(num):
    divs = [i for i in range(1, int(math.sqrt(num)) + 1) if num % i == 0]
    return divs + [num // i for i in reversed(divs) if i != num // i]


def triangular_number(n: int) -> int:
    return n * (n + 1) // 2


def solve(coeffs: list, rs: list) -> list:
    """ Solve n linear equations with n unknowns.
        a11 x + a12 y + a13 z + ... = r1
        ...
        an1 x + an2 y + an3 z + ... = rn

        Pass coefficients in list of lists:
        [[a11, a12, a13, ..., a1n], ..., [an1, an2, an3, ..., ann]]
        and the right sides as another list:
        [r1, r2, ..., rn]

        Returns solution for [x, y, z, ...]
        """

    # transform to equations like this: a*x + b*y + c*z + ... - r = 0
    eqs = []
    for cs, r in zip(coeffs, rs):
        eqs.append(cs + [-r])

    remaining_eqs = []
    while eqs:
        # find an equation whose first element is not zero
        eq, idx = next((e, i) for i, e in enumerate(eqs) if e[0] != 0)
        # add this equation with the non zero first element eliminated
        eq = [-coeff / eq[0] for coeff in eq[1:]]
        remaining_eqs.append(eq)
        eqs.pop(idx)

        # eliminate first element from all other equations
        for other_eq in eqs:
            for j, coeff in enumerate(eq):
                other_eq[j + 1] += other_eq[0] * coeff
            other_eq.pop(0)

    solutions = [remaining_eqs.pop(-1)[0]]
    for i, eq in enumerate(reversed(remaining_eqs)):
        solutions.append(sum([a * b for a, b in zip_longest(eq, reversed(solutions), fillvalue=1)]))
    solutions.reverse()

    return solutions


def int_solve(coeffs, rs):
    """ see :func:`~solve` for description of arguments
        returns None in all dimensions if there is no integer solution
    """
    solutions = solve(coeffs, rs)

    solutions = list(map(lambda x: int(x + .5), solutions))
    for cs, r in zip(coeffs, rs):
        if sum([c * a for c, a in zip(cs, solutions)]) != r:
            return [None] * len(rs)

    return solutions
