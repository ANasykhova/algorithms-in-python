import random
from copy import deepcopy

import pytest
from homework_8.graph.solution import connected_components


def check_result(graph, answer):
    before = deepcopy(graph)
    result = connected_components(graph)
    assert graph == before
    assert len(result) == len(answer)
    assert all(len(part) == len(set(part)) for part in result)
    assert {frozenset(part) for part in result} == {
        frozenset(part) for part in answer
    }


# Пустой граф, одна вершина, несколько изолированных, связный граф
@pytest.mark.parametrize("graph, answer", [
    ({}, []),
    ({0: []}, [{0}]),
    ({0: [], 1: [], 2: []}, [{0}, {1}, {2}]),
    ({0: [1], 1: [0]}, [{0, 1}]),
    ({0: [1, 2], 1: [0, 2], 2: [0, 1]}, [{0, 1, 2}]),
    ({0: [1, 2, 3], 1: [0], 2: [0], 3: [0]}, [{0, 1, 2, 3}]),
    ({0: [1, 2], 1: [3], 2: [3], 3: [], 4: [5], 5: [], 6: []},
     [{0, 1, 2, 3}, {4, 5}, {6}]),
])
def test_basic(graph, answer):
    check_result(graph, answer)


# Петли, кратные ребра, отсутствующие ключи, разные типы меток
@pytest.mark.parametrize("graph, answer", [
    ({0: [0]}, [{0}]),
    ({0: [0, 1, 1], 1: [0], 2: [2]}, [{0, 1}, {2}]),
    ({0: [], 1: [0]}, [{0, 1}]),
    ({0: [2], 1: [2]}, [{0, 1, 2}]),
    ({"a": ["b"]}, [{"a", "b"}]),
    ({None: [1], 1: ["x"], "y": []}, [{None, 1, "x"}, {"y"}]),
])
def test_edge_cases(graph, answer):
    check_result(graph, answer)


# Глубокий граф и широкий граф, без рекурсии и повторов в стеке
@pytest.mark.parametrize("number", [2000, 10000])
def test_large(number):
    chain = {i: [i + 1] for i in range(number - 1)}
    star = {0: list(range(1, number))}
    for graph in (chain, star):
        check_result(graph, [set(range(number))])


# Независимый эталон - объединение множеств через DSU
@pytest.mark.parametrize("seed", range(10))
def test_random_graphs(seed):
    rng = random.Random(seed)
    for probability in (0, 0.05, 0.2, 0.8, 1):
        number = 30
        graph = {i: [] for i in range(number)}
        parent = list(range(number))

        def find(vertex):
            while parent[vertex] != vertex:
                vertex = parent[vertex]
            return vertex

        for i in range(number):
            for j in range(i, number):
                if rng.random() < probability:
                    graph[i].append(j)
                    parent[find(i)] = find(j)

        groups = {}
        for vertex in range(number):
            groups.setdefault(find(vertex), set()).add(vertex)
        check_result(graph, list(groups.values()))
