import datetime
from collections import deque, defaultdict
from functools import cache
import pydot

begin_time = datetime.datetime.now()

def print_graph(graph):
    g = pydot.Dot()
    g.add_node(pydot.Node('fft', shape='rectangle', color='red', style='filled'))
    g.add_node(pydot.Node('dac', shape='rectangle', color='red', style='filled'))
    for node, targets in graph.items():
        for target in targets:
            g.add_edge(pydot.Edge(node, target))
    g.write_png("graph.png")


def part1(start, end):
    q = deque([start])
    paths = 0

    while q:
        cur = q.popleft()

        if cur == end:
            paths += 1
        else:
            q.extend(graph[cur]) if cur in graph else None

    return paths

@cache
def rev_trav(start, end):
    if start == end:
        return 1
    elif start not in rgraph:
        return 0
    else:
        return sum(rev_trav(pred, end) for pred in rgraph[start])


graph = {}
rgraph = defaultdict(list)
with open('./input.txt') as f:
    while line := f.readline().rstrip():
        src, tgts = line.split(': ')
        graph[src] = tgts.split(' ')
        for pred in graph[src]:
            rgraph[pred].append(src)

print(f'Part1: {part1("you", "out")}')
# print_graph(graph)

fft2svr = rev_trav('fft', 'svr')
dac2fft = rev_trav('dac', 'fft')
out2dac = rev_trav('out', 'dac')

dac2svr = rev_trav('dac', 'svr')
fft2dac = rev_trav('fft', 'dac')
out2fft = rev_trav('out', 'fft')

print(f'Part2: {(fft2svr * dac2fft * out2dac) + (dac2svr * fft2dac * out2fft)}')
print(datetime.datetime.now() - begin_time)
