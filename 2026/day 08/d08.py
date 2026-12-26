import datetime
import functools
from math import sqrt, ceil

import math

begin_time = datetime.datetime.now()

def generate_pw(seed: str, pstart: int, plength: int) -> str:
    pw = seed
    extend_run = 1
    while len(pw) < plength + pstart:
        substr = pw[extend_run-1:2*extend_run-1][::-1]
        # print(f'{extend_run}: {substr}')
        pw += substr
        extend_run += 1

    return pw[pstart-1:pstart+plength-1]

with open('./input.txt') as f:
    lines = f.readlines()
    seed = lines[0][len('Seed: '):-1]
    pstart = int(lines[1][len('Password start: '):-1])
    plength = int(lines[2][len('Password length: '):-1])
    print(f'seed {seed} password start {pstart} & length {plength}')

part1 = generate_pw(seed, pstart, plength)
print(f'part 1: {part1}')
assert part1 in ['vgqwghpqwmbhpqvq', 'dceacbed']


def inverse_gauss_sum(p: int):
    # this one works as well but is not as robust
    # return math.ceil((-1 + sqrt(1 + 8 * p)) / 2)

    r = math.isqrt(1 + 8 * p)
    n = (r - 1) // 2
    if n * (n + 1) // 2 < p:     # still too small -> round up
        n += 1

    return n


@functools.cache
def get_seed(p):
    if 1 <= p <= len(seed):
        return seed[p - 1]
    else:
        # correct offset since the whole N(N+1)/2 is only valid after len(seed) elements
        p = p - len(seed)
        # get step N which the index num is part of
        N = inverse_gauss_sum(p)
        # offset within the Nth step
        N_offset = (N * (N + 1)) // 2 - p
        # calc index and recurse
        seed_idx = N + N_offset
        return get_seed(seed_idx)

# well.. fuck
pstart += 100_000_000_000_000
target = pstart + plength - 1      # needed length of the string, pstart counts from 1
steps_needed = ceil(sqrt(target * 2))
# L(n) - L(n-1) = n, so one step less is still enough as long as L(n) - target >= n
while 0 < steps_needed <= len(seed) + steps_needed * (steps_needed + 1) // 2 - target:
    steps_needed -= 1
part2 = ''.join(get_seed(n) for n in range(pstart, pstart + plength))
print(f'part 2: {part2}')
# is functools.cache even needed?
print(f'cache hits {get_seed.cache_info()}')
assert part2 == 'mbqpqvgmbhpwqvgm'
# part2 = generate_pw(seed, pstart, plength)
print(datetime.datetime.now() - begin_time)
