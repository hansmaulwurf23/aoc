import datetime
import operator

from aopython import merge_intervals

begin_time = datetime.datetime.now()


def run_prog(acc: int, prog: list, conditions: list):
    for (op, operand), (condition, condop) in zip(prog, conditions):
        if condition is None or condition(acc, condop):
            acc = op(operand, acc)

    return acc


def to_intervals(numbers: set) -> set:
    """
    turns a set of integers into a set of (start, end) intervals, both inclusive
    e.g. {1, 2, 3, 7, 9, 10} -> {(1, 3), (7, 7), (9, 10)}
    """
    intervals = set()
    if not numbers:
        return intervals

    sorted_numbers = sorted(numbers)
    start = end = sorted_numbers[0]
    for number in sorted_numbers[1:]:
        if number == end + 1:
            end = number
        else:
            intervals.add((start, end))
            start = end = number
    intervals.add((start, end))

    return intervals

def run_with_all_entries(prog, inverse_prog, conditions):
    results = {2026}
    run = 0
    for (op, operand), (condition, condop), (oop, oope) in (zip(inverse_prog[::-1], conditions[::-1], prog[::-1])):
        nxt_result = set()
        run += 1
        for nxt in results:
            acc = op(operand, nxt)
            # check of operation was to run or not
            cond_eval = condition(acc, condop) if condition is not None else None
            # print(f'{nxt} -> {acc} cond {cond_eval} {cond}')
            if cond_eval == True:
                # condition was met
                nxt_result.add(acc)
            elif cond_eval == False:
                # since condition was False, add the unchanged nxt again
                # only if oop does not the same?
                if oop(oope, acc) != nxt:
                    nxt_result.add(nxt)
            elif cond_eval is None:
                nxt_result.add(acc)

            # since acc == nxt if condition is not met, check if condition is also not met with nxt and add it as result then
            if condition is not None and condition(nxt, condop) == False:
                nxt_result.add(nxt)

        print(run, sorted(to_intervals(nxt_result)))
        results = nxt_result

    assert results == {412,      415, 416, 421, 422, 423, 424, 429, 430,      433, 438,      441, 442, 447, 448, 449, 450, 455, 456,      459, 460,      463, 464, 469, 470, 471, 472, 477, 478,      481, 486,      489, 490, 495, 496, 497, 498, 503, 504,      507}
    return to_intervals(results)


# all operations with the operator and the given operand (its all +/- and in - the literal comes always first (LHS))
prog = []
# all conditions (or (None, None))
conditions = []
# all inverse operations from prog
inverse_prog = []
with open('./code00.txt') as f:
    while line := f.readline().rstrip():
        parts = line[len('acc = '):].split(' ')
        # conditional involved
        cond = (None, None)
        if len(parts) > 3:
            if parts[5] == '>':
                cond = (operator.gt, int(parts[-1]))
            elif parts[5] == '<':
                cond = (operator.lt, int(parts[-1]))
            else:
                raise ValueError(f'unknown op in condition: {parts[5]}')

        conditions.append(cond)

        if parts[1] == '+':
            # nxt = prv + op -> prv = nxt - op
            prog.append((operator.add, int(parts[2])))
            inverse_prog.append((operator.add, -int(parts[2])))
        elif parts[1] == '-':
            prog.append((operator.sub, int(parts[0])))
            inverse_prog.append((operator.sub, int(parts[0])))
        else:
            raise ValueError(f'unknown operation: {parts[1]}')


part1 = run_prog(2026, prog, conditions)
print(f'part1: {part1}')
assert part1 in [2202994580, 3545]

reference = run_with_all_entries(prog, inverse_prog, conditions)

intvls = {(2026,2026)}
run = 0
for (op, operand), (condition, condop), (oop, oope) in (zip(inverse_prog[::-1], conditions[::-1], prog[::-1])):
# for (op, operand), (condition, condop) in zip(inverse_prog[::-1], conditions[::-1]):
    run += 1
    nxt_intvls = set()
    for intl in intvls:
        if condition is None:
            nxt_intvls.add(tuple(sorted(op(operand, b) for b in intl)))
            continue

        lo, hi = intl
        # uncond = part of intl which is false in condition, rest = cannot be built directly via wrong condition
        uncond, rest = None, None

        # FIXME dead ends?! (possibilities may rely on actual op!)
        if lo <= condop <= hi:
            if condition == operator.lt:
                uncond = (condop, hi)
                rest = (lo, condop - 1) if lo < condop else None
            else:
                uncond = (lo, condop)
                rest = (condop + 1, hi) if hi > condop else None
            if rest is not None:
                print(rest)
                nxt_intvls.add(rest)
        elif operator.lt and condop <= lo:
            uncond = intl
        elif operator.gt and condop >= hi:
            uncond = intl

        if uncond:
            nxt_intvls.add(uncond)
            extra = tuple(sorted(op(operand, b) for b in uncond))
            if all(condition(e, condop) for e in extra):
                nxt_intvls.add(extra)

    intvls = merge_intervals(nxt_intvls)
    print(run, sorted(intvls))

intvls = set(intvls)
print(f'intvls: {len(intvls)} {intvls}')
print(f'diff {reference - intvls}')
values = sum(map(lambda x: max(x) - min(x) + 1, intvls))
print(f'values: {values}')
# ex1 = {412,      415, 416, 421, 422, 423, 424, 429, 430,      433, 438,      441, 442, 447, 448, 449, 450, 455, 456,      459, 460,      463, 464, 469, 470, 471, 472, 477, 478,      481, 486,      489, 490, 495, 496, 497, 498, 503, 504,      507}
# res = {412, 413, 415, 416, 421, 422, 423, 424, 429, 430, 432, 433, 438, 439, 441, 442, 447, 448, 449, 450, 455, 456, 458, 459, 460, 461, 463, 464, 469, 470, 471, 472, 477, 478, 480, 481, 486, 487, 489, 490, 495, 496, 497, 498, 503, 504, 506, 507}
# assert results in [ex1], ex1
# wrongs = {413, 432, 439, 458, 461, 480, 487, 506}
# for w in wrongs:
#     print(run_prog(w, prog))
print(datetime.datetime.now() - begin_time)
