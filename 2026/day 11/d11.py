import datetime
import operator

from aopython import merge_intervals

begin_time = datetime.datetime.now()

START, TARGET = 2026, 2026

# expected intervals of the example after each step (counted from the last line upwards)
EXAMPLE_STAGES = {
    1: [(2385, 2385)],
    2: [(2384, 2385)],
    3: [(2384, 2385)],
    4: [(2380, 2381), (2384, 2385)],
    5: [(2380, 2380), (2383, 2384)],
    6: [(2380, 2380), (2383, 2384), (2389, 2390), (2393, 2393)],
    7: [(1544, 1544), (1547, 1548), (1553, 1554), (1557, 1557)],
    8: [(1544, 1544), (1547, 1548), (1553, 1556), (1561, 1562), (1565, 1565)],
    9: [(1031, 1031), (1034, 1035), (1040, 1043), (1048, 1049), (1052, 1052)],
    10: [(1031, 1031), (1034, 1035), (1040, 1043), (1048, 1049), (1052, 1052),
         (1057, 1057), (1060, 1061), (1066, 1069), (1074, 1075), (1078, 1078)],
    11: [(460, 460), (463, 464), (469, 472), (477, 478), (481, 481),
         (486, 486), (489, 490), (495, 498), (503, 504), (507, 507)],
    12: [(412, 412), (415, 416), (421, 424), (429, 430), (433, 433), (438, 438), (441, 442),
         (447, 450), (455, 456), (459, 460), (463, 464), (469, 472), (477, 478), (481, 481),
         (486, 486), (489, 490), (495, 498), (503, 504), (507, 507)],
}


def read_program(filename):
    """
    returns three lists with one entry per line:
    prog:         (operator, operand) of the operation
    inverse_prog: (operator, operand) of the inverse operation
    conditions:   (comparison, operand) of the condition, or (None, None) for unconditional lines
    """
    prog, inverse_prog, conditions = [], [], []
    with open(filename) as f:
        while line := f.readline().rstrip():
            parts = line[len('acc = '):].split(' ')

            condition = (None, None)
            if len(parts) > 3:
                if parts[5] == '>':
                    condition = (operator.gt, int(parts[-1]))
                elif parts[5] == '<':
                    condition = (operator.lt, int(parts[-1]))
                else:
                    raise ValueError(f'unknown op in condition: {parts[5]}')
            conditions.append(condition)

            if parts[1] == '+':
                # nxt = prv + c  ->  prv = nxt - c
                prog.append((operator.add, int(parts[2])))
                inverse_prog.append((operator.add, -int(parts[2])))
            elif parts[1] == '-':
                # nxt = c - prv  ->  prv = c - nxt (the operation is its own inverse)
                prog.append((operator.sub, int(parts[0])))
                inverse_prog.append((operator.sub, int(parts[0])))
            else:
                raise ValueError(f'unknown operation: {parts[1]}')

    return prog, inverse_prog, conditions


def run_prog(acc: int, prog: list, conditions: list):
    for (op, operand), (condition, coperand) in zip(prog, conditions):
        if condition is None or condition(acc, coperand):
            acc = op(operand, acc)

    return acc


def predecessors(interval, inverse, condition):
    """
    returns all intervals of values that one line turns into a value of the given interval

    a value v of the interval has up to two predecessors:
    - shifted: the inverse operation applied to v, valid only if the condition is TRUE for it
               (otherwise the line would not have changed it)
    - noop:    v itself, valid only if the condition is FALSE for it
               (otherwise the line would have changed it)
    """
    op, operand = inverse
    comparison, coperand = condition
    lo, hi = interval

    shifted_lo, shifted_hi = sorted((op(operand, lo), op(operand, hi)))

    if comparison is None:
        # unconditional line: always shifted
        return [(shifted_lo, shifted_hi)]

    result = []
    if comparison == operator.lt:
        # shifted needs  value <  coperand  (TRUE)
        if shifted_lo < coperand:
            result.append((shifted_lo, min(shifted_hi, coperand - 1)))
        # noop needs     value >= coperand  (FALSE)
        if hi >= coperand:
            result.append((max(lo, coperand), hi))
    else:
        # shifted needs  value >  coperand  (TRUE)
        if shifted_hi > coperand:
            result.append((max(shifted_lo, coperand + 1), shifted_hi))
        # noop needs     value <= coperand  (FALSE)
        if lo <= coperand:
            result.append((lo, min(hi, coperand)))

    return result


def start_intervals(inverse_prog, conditions, stages=None):
    """
    walks the program from the last line upwards and returns all intervals of start values
    that end up at TARGET. If stages is given, the intervals after each step are checked against it.
    """
    intervals = [(TARGET, TARGET)]
    for step, (inverse, condition) in enumerate(zip(inverse_prog[::-1], conditions[::-1]), start=1):
        nxt_intervals = []
        for interval in intervals:
            nxt_intervals += predecessors(interval, inverse, condition)
        intervals = merge_intervals(nxt_intervals)

        if stages is not None:
            assert intervals == stages[step], f'step {step}: {intervals} <-> {stages[step]}'

    return intervals


def count_values(intervals):
    return sum(hi - lo + 1 for lo, hi in intervals)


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


def start_values_brute_force(inverse_prog, conditions):
    """
    same as start_intervals, but with single values: only usable for the example
    """
    values = {TARGET}
    for (op, operand), (comparison, coperand) in zip(inverse_prog[::-1], conditions[::-1]):
        nxt_values = set()
        for value in values:
            shifted = op(operand, value)
            if comparison is None or comparison(shifted, coperand):
                nxt_values.add(shifted)
            if comparison is not None and not comparison(value, coperand):
                nxt_values.add(value)
        values = nxt_values

    return values


def check_example():
    prog, inverse_prog, conditions = read_program('./code00.txt')
    assert run_prog(START, prog, conditions) == 3545

    intervals = start_intervals(inverse_prog, conditions, EXAMPLE_STAGES)
    brute_force = start_values_brute_force(inverse_prog, conditions)
    assert set(intervals) == to_intervals(brute_force)
    assert count_values(intervals) == 40

    # every found start value really ends up at TARGET
    assert all(run_prog(value, prog, conditions) == TARGET for value in brute_force)


check_example()

prog, inverse_prog, conditions = read_program('./input.txt')

part1 = run_prog(START, prog, conditions)
print(f'part1: {part1}')
assert part1 in [2202994580, 3545]

part2 = count_values(start_intervals(inverse_prog, conditions))
print(f'part2: {part2}')
print(datetime.datetime.now() - begin_time)
