import random
from collections import deque
from copy import deepcopy

import pytest
from homework_8.dag.solution import cycle_or_toposort


def check_result(graph, answer):
    before = deepcopy(graph)
    has_cycle, result = cycle_or_toposort(graph)
    assert graph == before
    assert has_cycle is answer

    edges = {(u, v) for u, neighbors in graph.items() for v in neighbors}
    vertices = set(graph) | {v for _, v in edges}

    if has_cycle:
        assert len(result) >= 2
        assert result[0] == result[-1]
        assert len(set(result[:-1])) == len(result) - 1
        assert all((u, v) in edges for u, v in zip(result, result[1:]))
    else:
        assert len(result) == len(vertices)
        assert set(result) == vertices
        position = {vertex: i for i, vertex in enumerate(result)}
        assert all(position[u] < position[v] for u, v in edges)


# Ациклические графы, разные допустимые порядки, ребра в черные вершины
@pytest.mark.parametrize("graph", [
    {},
    {0: []},
    {0: [], 1: [], 2: []},
    {0: [1], 1: [2], 2: []},
    {0: [1, 2], 1: [3], 2: [3], 3: []},
    {0: [1, 2], 1: [2], 2: []},
    {0: [], 1: [0]},
    {0: [1], 2: [3], 4: []},
    {0: [1, 1], 1: [2]},
    {None: [1], 1: ["x"]},
])
def test_dag(graph):
    check_result(graph, False)


# Петля, короткий цикл, цикл внутри пути и отдельной компоненты
@pytest.mark.parametrize("graph", [
    {0: [0]},
    {0: [1], 1: [0]},
    {0: [1], 1: [2], 2: [3], 3: [1]},
    {0: [1, 2], 1: [3], 2: [3], 3: [1]},
    {0: [1], 2: [3], 3: [2]},
    {0: [1, 1], 1: [0]},
    {0: [1], 1: [0, 2], 2: [2]},
    {None: [1], 1: ["x"], "x": [None]},
])
def test_cycles(graph):
    check_result(graph, True)


# Глубокий DFS с циклом и без него
@pytest.mark.parametrize("number", [2000, 10000])
@pytest.mark.parametrize("answer", [False, True])
def test_large(number, answer):
    graph = {i: [i + 1] for i in range(number - 1)}
    if answer:
        graph[number - 1] = [number // 2]
    check_result(graph, answer)


# Независимый эталон - алгоритм Кана, проверяем и случайные DAG
@pytest.mark.parametrize("seed", range(10))
def test_random_graphs(seed):
    rng = random.Random(seed)
    number = 20
    for acyclic in (False, True):
        for probability in (0, 0.05, 0.2, 1):
            graph = {i: [] for i in range(number)}
            labels = list(graph)
            rng.shuffle(labels)
            for i, u in enumerate(labels):
                for v in labels[i + 1:] if acyclic else labels:
                    if rng.random() < probability:
                        graph[u].append(v)
            degree = dict.fromkeys(graph, 0)
            for neighbors in graph.values():
                for v in neighbors:
                    degree[v] += 1
            queue = deque(v for v in degree if degree[v] == 0)
            processed = 0
            while queue:
                u = queue.popleft()
                processed += 1
                for v in graph[u]:
                    degree[v] -= 1
                    if degree[v] == 0:
                        queue.append(v)
            answer = processed != number
            if acyclic:
                assert not answer
            check_result(graph, answer)
