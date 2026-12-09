import random
from copy import deepcopy
from math import inf, nan

import pytest
from homework_8.dijkstra.solution import dijkstra, restore_path


def check_result(graph, source, answer):
    before = deepcopy(graph)
    distances, parent = dijkstra(graph, source)
    assert graph == before
    assert distances == answer
    assert source not in parent
    assert set(parent) == {
        vertex for vertex, distance in answer.items()
        if vertex != source and distance != inf
    }

    for target, distance in answer.items():
        path = restore_path(parent, source, target)
        if distance == inf:
            assert path == []
            continue

        assert path[0] == source and path[-1] == target
        assert len(path) == len(set(path))
        weight = 0
        for vertex, neighbor in zip(path, path[1:]):
            # Учитываем кратные ребра и берем минимальный вес
            weight += min(w for v, w in graph.get(vertex, ()) if v == neighbor)
        if isinstance(distance, float):
            assert weight == pytest.approx(distance)
        else:
            assert weight == distance


# Базовые, недостижимые вершины, улучшение старой записи
@pytest.mark.parametrize("graph, source, answer", [
    ({0: []}, 0, {0: 0}),
    ({0: [], 1: []}, 0, {0: 0, 1: inf}),
    ({0: [(1, 4)], 1: [(0, 4)]}, 0, {0: 0, 1: 4}),
    ({0: [(1, 10), (2, 1)], 2: [(1, 2)], 1: [(3, 1)], 3: [], 4: []},
     0, {0: 0, 1: 3, 2: 1, 3: 4, 4: inf}),
    ({0: [(1, 4), (2, 1)], 1: [(3, 1)], 2: [(1, 2), (3, 5)], 3: [], 4: []},
     0, {0: 0, 1: 3, 2: 1, 3: 4, 4: inf}),
])
def test_basic(graph, source, answer):
    check_result(graph, source, answer)


# Нулевой цикл, петли, кратные ребра, равные расстояния, разные метки
@pytest.mark.parametrize("graph, source, answer", [
    ({0: [(1, 9), (1, 2)], 1: [(1, 0), (2, 0)], 2: [(1, 0)]},
     0, {0: 0, 1: 2, 2: 2}),
    ({0: [(0, 0)]}, 0, {0: 0}),
    ({0: [(1, 1)]}, 1, {0: inf, 1: 0}),
    ({0: [(1, 1)]}, 0, {0: 0, 1: 1}),
    ({"s": [(1, 1), ("x", 1)], 1: [(None, 1)], "x": [(None, 1)]},
     "s", {"s": 0, 1: 1, "x": 1, None: 2}),
    ({None: [(1, 0)]}, None, {None: 0, 1: 0}),
    ({0: [(1, 0.25)], 1: [(2, 0.5)]}, 0, {0: 0, 1: 0.25, 2: 0.75}),
    ({0: [(1, 10**500)]}, 0, {0: 0, 1: 10**500}),
])
def test_edge_cases(graph, source, answer):
    check_result(graph, source, answer)


# Некорректный старт или вес (в том числе в недостижимой части)
@pytest.mark.parametrize("graph, source", [
    ({}, 0),
    ({0: []}, 1),
    ({0: [(1, -1)]}, 0),
    ({0: [], 1: [(2, -1)]}, 0),
    ({0: [(1, inf)]}, 0),
    ({0: [(1, -inf)]}, 0),
    ({0: [(1, nan)]}, 0),
])
def test_invalid(graph, source):
    with pytest.raises(ValueError):
        dijkstra(graph, source)


# Большая цепочка, проверяем расстояния и восстановление длинного пути
@pytest.mark.parametrize("number", [2000, 10000])
def test_large(number):
    graph = {i: [(i + 1, 2)] for i in range(number - 1)}
    distances, parent = dijkstra(graph, 0)
    assert distances == {i: 2 * i for i in range(number)}
    assert restore_path(parent, 0, number - 1) == list(range(number))


# Независимый эталон - Беллман-Форд на графах разной плотности
@pytest.mark.parametrize("seed", range(10))
def test_random_graphs(seed):
    rng = random.Random(seed)
    number = 15
    for probability in (0, 0.1, 0.4, 1):
        graph = {i: [] for i in range(number)}
        for i in range(number):
            for j in range(number):
                if rng.random() < probability:
                    graph[i].append((j, rng.randint(0, 20)))
        source = rng.randrange(number)
        answer = dict.fromkeys(graph, inf)
        answer[source] = 0
        for _ in range(number - 1):
            for vertex, edges in graph.items():
                for neighbor, weight in edges:
                    answer[neighbor] = min(answer[neighbor], answer[vertex] + weight)
        check_result(graph, source, answer)


# Вес неподходящего типа
@pytest.mark.parametrize("weight", [True, "2", None, 1 + 2j])
def test_invalid_weight_type(weight):
    with pytest.raises(TypeError):
        dijkstra({0: [(1, weight)]}, 0)


# Переполнение float не должно выдавать ложную недостижимость
def test_float_overflow():
    graph = {0: [(1, 1e308)], 1: [(2, 1e308)]}
    with pytest.raises(OverflowError):
        dijkstra(graph, 0)
