import datetime
from math import sqrt, ceil

begin_time = datetime.datetime.now()

def generate_pw(seed: str, pstart: int, plength: int) -> str:
    pw = seed
    extend_run = 1
    while len(pw) < plength + pstart:
        substr = pw[extend_run-1:2*extend_run-1]
        pw += substr[::-1]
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

# well.. fuck
pstart += 100_000_000_000_000
steps_needed = ceil(sqrt((pstart + plength) * 2))
while len(seed) + (steps_needed * (steps_needed + 1) // 2) > pstart + plength:
    if len(seed) + (steps_needed * (steps_needed + 1) // 2) - pstart - plength > steps_needed:
        steps_needed -= 1
    else:
        break
print(f'part 2: {steps_needed}')
# part2 = generate_pw(seed, pstart, plength)
print(datetime.datetime.now() - begin_time)
