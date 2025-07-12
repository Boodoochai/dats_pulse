import math
from collections import defaultdict
import heapq


def move_unit(arena, mem, unit, kryt, priyat, target) -> list:
    """
    Возвращает путь для юнита с учетом привлекательности и крутости клеток

    Параметры:
    arena - текущее состояние игрового поля (JSON)
    mem - память с информацией о позициях ресурсов и врагов
    unit - ID муравья
    kryt - функция крутости клетки (q, r) -> float
    priyat - функция привлекательности клетки (q, r) -> float
    target - целевая позиция (q, r)

    Возвращает:
    Список позиций [(q1, r1), (q2, r2), ...] для движения
    """
    # Находим текущую позицию юнита
    ant = next(a for a in arena["ants"] if a["id"] == unit)
    start = (ant["q"], ant["r"])

    # Получаем характеристики юнита
    speed = get_speed(ant["type"])

    # Собираем информацию о карте
    graph = build_graph(arena, mem)

    # Вычисляем значения для всех видимых клеток
    values = {}
    for pos in graph.keys():
        # Комбинируем привлекательность и крутость
        values[pos] = priyat(pos) + kryt(pos)

    # Находим оптимальный путь
    path = find_path(start, target, graph, values, speed)

    return path


def build_graph(arena, mem):
    """Строит граф доступных перемещений"""
    graph = defaultdict(list)

    # Добавляем видимые клетки из текущего состояния
    for tile in arena["map"]:
        pos = (tile["q"], tile["r"])
        # Добавляем только проходимые клетки
        if tile["type"] != 5:  # Исключаем камни
            graph[pos] = get_neighbors(pos)

    # Добавляем клетки из памяти
    for pos in mem.get("known_tiles", {}):
        if pos not in graph:
            graph[pos] = get_neighbors(pos)

    return graph


def get_neighbors(pos):
    """Возвращает соседние гексы в гексагональной сетке"""
    q, r = pos
    if r % 2 == 0:
        return [
            (q + 1, r), (q, r - 1), (q - 1, r - 1),
            (q - 1, r), (q - 1, r + 1), (q, r + 1)
        ]
    else:
        return [
            (q + 1, r - 1), (q + 1, r), (q, r - 1),
            (q - 1, r), (q, r + 1), (q + 1, r + 1)
        ]


def find_path(start, target, graph, values, max_cost):
    """
    Находит оптимальный путь с помощью модифицированного алгоритма Дейкстры
    с учетом значений клеток и ограничения по стоимости
    """
    # Инициализация
    best_scores = defaultdict(lambda: -math.inf)
    best_paths = {}
    costs = {}
    queue = []

    # Начальная позиция
    best_scores[start] = values.get(start, 0)
    best_paths[start] = [start]
    costs[start] = 0
    heapq.heappush(queue, (-best_scores[start], start))

    while queue:
        _, current = heapq.heappop(queue)

        # Если достигли цели, возвращаем путь
        if current == target:
            return best_paths[current][1:]  # Исключаем стартовую позицию

        # Перебираем соседей
        for neighbor in graph.get(current, []):
            # Рассчитываем новую стоимость пути
            new_cost = costs[current] + 1  # Базовая стоимость 1 ОП за шаг

            # Проверяем ограничение по скорости
            if new_cost > max_cost:
                continue

            # Рассчитываем новое значение пути
            neighbor_value = values.get(neighbor, 0)
            new_score = best_scores[current] + neighbor_value

            # Если нашли лучший путь
            if new_score > best_scores.get(neighbor, -math.inf):
                best_scores[neighbor] = new_score
                costs[neighbor] = new_cost
                new_path = best_paths[current] + [neighbor]
                best_paths[neighbor] = new_path
                heapq.heappush(queue, (-new_score, neighbor))

    # Если не достигли цели, возвращаем лучший найденный путь
    if best_paths:
        # Находим клетку с максимальной ценностью в пределах досягаемости
        best_pos = max(best_paths.keys(), key=lambda p: best_scores[p])
        return best_paths[best_pos][1:]  # Исключаем стартовую позицию

    return []  # Нет доступных путей


def get_speed(ant_type):
    """Возвращает скорость для каждого типа муравьев"""
    # 0: Worker, 1: Soldier, 2: Scout
    return {
        0: 5,  # Worker
        1: 4,  # Soldier
        2: 7  # Scout
    }.get(ant_type, 1)

def do_moves(arena, logs, mem):
    
    return []