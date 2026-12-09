"""
№2. Dijkstra's
Дан взвешенный граф в виде словаря списков пар (вершина, вес)
Нужно найти кратчайшие расстояния от стартовой вершины до остальных
Для неориентированного графа ребра задаются в обе стороны
Веса - конечные неотрицательные int или float, кроме bool
Стартовая вершина должна присутствовать в графе (ключ или сосед)
Если вычисляемая длина пути не представима как конечный float,
выбрасываем OverflowError вместо неверного ответа inf

Решение: алгоритм Дейкстры с minheap
1) собираем все вершины, проверяем веса, расстояния заполняем inf
   расстояние до стартовой вершины = 0
2) в куче храним (расстояние, номер записи, вершина)
   номер нужен, чтобы при равных расстояниях не сравнивать вершины
3) извлекаем минимальную запись, устаревшие записи пропускаем
4) для каждого соседа проверяем путь через текущую вершину
   если новый путь строго короче, обновляем расстояние и предка
   новую запись добавляем в кучу, старую не удаляем вручную
5) после опустошения кучи возвращаем расстояния и словарь предков
   недостижимые вершины сохраняют inf

Корректность:
Каждое конечное расстояние соответствует длине найденного пути
При извлечении актуальной записи с минимумом расстояние окончательное
Если бы был более короткий путь, на нем нашлась бы первая еще не
обработанная вершина с расстоянием меньше извлеченного минимума
Ее расстояние уже было бы обновлено при обработке предшественника
(все веса неотрицательные), что противоречит выбору минимума
Строгое сравнение при релаксации предотвращает повторные вставки
при циклах нулевого веса

Сложность:
V - число вершин, E - число ребер (записей в списках смежности)
O(V + E log(E + 2)) по времени - обход ребер и операции кучи
O(V + E) по памяти - расстояния, предки и записи кучи
Каждое ребро рассматриваем не более одного раза после проверки записи
Успешных релаксаций не больше E, размер кучи не больше E + 1
Для простого графа время также O((V + E) log(V + 1))
Копию списка смежности не создаем
Восстановление пути: O(V) по времени и памяти - проход по цепочке предков

Визуализация:
A: [(B, 4), (C, 1)], B: [(D, 1)], C: [(B, 2), (D, 5)]
D: [], E: []
Старт = A
Кучу показываем как упорядоченный набор записей без номеров

Извлекаем | d(A), d(B), d(C), d(D), d(E) | Куча после шага
Старт     | 0, inf, inf, inf, inf       | [(0, A)]
(0, A)    | 0, 4, 1, inf, inf           | [(1, C), (4, B)]
(1, C)    | 0, 3, 1, 6, inf             | [(3, B), (4, B), (6, D)]
(3, B)    | 0, 3, 1, 4, inf             | [(4, B), (4, D), (6, D)]
(4, B)    | без изменений, пропуск      | [(4, D), (6, D)]
(4, D)    | без изменений               | [(6, D)]
(6, D)    | без изменений, пропуск      | []

Ответ: {A: 0, B: 3, C: 1, D: 4, E: inf}
Путь до D: A => C => B => D, длина = 1 + 2 + 1 = 4
"""

from heapq import heappop, heappush
from itertools import count
from math import inf, isfinite


def dijkstra(graph, source):
    distances = dict.fromkeys(graph, inf)
    for edges in graph.values():
        for neighbor, weight in edges:
            if isinstance(weight, bool) or not isinstance(weight, (int, float)):
                raise TypeError("Вес должен быть int или float")
            if weight < 0 or (isinstance(weight, float) and not isfinite(weight)):
                raise ValueError("Вес должен быть конечным и неотрицательным")
            distances.setdefault(neighbor, inf)

    if source not in distances:
        raise ValueError("Стартовой вершины нет в графе")

    distances[source] = 0
    parent = {}
    ticket = count()
    heap = [(0, next(ticket), source)]

    while heap:
        distance, _, vertex = heappop(heap)
        if distance != distances[vertex]:
            continue

        for neighbor, weight in graph.get(vertex, ()):
            candidate = distance + weight
            if isinstance(candidate, float) and not isfinite(candidate):
                raise OverflowError("Длина пути не представима как конечный float")
            if candidate < distances[neighbor]:
                distances[neighbor] = candidate
                parent[neighbor] = vertex
                heappush(heap, (candidate, next(ticket), neighbor))

    return distances, parent


def restore_path(parent, source, target):
    if target != source and target not in parent:
        return []

    path = [target]
    while path[-1] != source:
        path.append(parent[path[-1]])

    return path[::-1]


if __name__ == "__main__":
    graph = {
        "A": [("B", 4), ("C", 1)],
        "B": [("D", 1)],
        "C": [("B", 2), ("D", 5)],
        "D": [],
        "E": []
    }
    distances, parent = dijkstra(graph, "A")
    print(distances)
    print(restore_path(parent, "A", "D"))
