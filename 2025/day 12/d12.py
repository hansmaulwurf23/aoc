import datetime

begin_time = datetime.datetime.now()


def parse_shapes(lines):
    shapes = []
    while lines:
        idx = lines.pop(0)
        shapes.append(tuple([lines.pop(0), lines.pop(0), lines.pop(0)]))
        lines.pop(0)
    return shapes


def parse_configs(lines):
    configs = []
    for l in lines:
        sz, numbs = l.split(': ')
        w, h = map(int, sz.split('x'))
        numbs = tuple(map(int, numbs.split(' ')))
        configs.append((w, h, numbs))
    return configs


shapes, configs = [], []
with open('./code00.txt') as f:
    lines = [l.rstrip() for l in f.readlines()]
    shapes = parse_shapes(lines[:5*6])
    configs = parse_configs(lines[5*6:])

print(shapes)
print(configs)
print(datetime.datetime.now() - begin_time)
