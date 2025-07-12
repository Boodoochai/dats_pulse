import math
from collections import defaultdict
import heapq

import strategia_razved
import strategia_voin
import strategia_sobir


def move_unit(arena, mem, unit_id, kryt, priyat, target) -> list:
    """
    Возвращает путь для юнита с учетом привлекательности и крутости клеток

    Параметры:
    arena - текущее состояние игрового поля (JSON)
    mem - экземпляр класса Memory
    unit_id - ID муравья
    kryt - функция крутости клетки (q, r) -> float
    priyat - функция привлекательности клетки (q, r) -> float
    target - целевая позиция (q, r)

    Возвращает:
    Список позиций [(q1, r1), (q2, r2), ...] для движения
    """
    # Находим текущую позицию юнита
    ant = next(a for a in arena["ants"] if a["id"] == unit_id)
    start = (ant["q"], ant["r"])

    # Получаем характеристики юнита
    speed = get_speed(ant["type"])

    # Строим граф доступных перемещений и словарь стоимостей
    graph, cost_map = build_graph(mem)

    # Вычисляем значения для всех клеток в графе
    values = {}
    for pos in graph.keys():
        # Комбинируем привлекательность и крутость
        values[pos] = priyat(pos[0], pos[1]) + kryt(pos[0], pos[1])

    # Находим оптимальный путь
    path = find_path(start, target, graph, values, cost_map, speed, mem)

    return path


def build_graph(mem):
    """Строит граф доступных перемещений и словарь стоимостей"""
    graph = defaultdict(list)
    cost_map = {}

    # Проходим по всем известным клеткам
    for pos, tile_data in mem.tiles.items():
        # Пропускаем непроходимые клетки (камни)
        if tile_data["type"] == 5:
            continue

        # Запоминаем стоимость перехода для этой клетки
        cost_map[pos] = tile_data.get("cost", 1)

        # Получаем соседей
        neighbors = mem.get_neighbors(pos[0], pos[1])
        for neighbor in neighbors:
            # Проверяем, известен ли сосед и проходим ли он
            if neighbor in mem.tiles and mem.tiles[neighbor]["type"] != 5:
                graph[pos].append(neighbor)

    return graph, cost_map


def find_path(start, target, graph, values, cost_map, max_cost, mem):
    """
    Находит оптимальный путь с помощью модифицированного алгоритма Дейкстры
    с учетом значений клеток и ограничения по стоимости
    """
    # Инициализация
    best_scores = defaultdict(lambda: -math.inf)
    best_paths = {}
    costs = {}
    queue = []

    # Проверяем, что стартовая позиция доступна
    if start not in graph:
        # Если стартовая позиция не в графе (например, на камне),
        # пытаемся найти ближайшую доступную позицию
        for neighbor in mem.get_neighbors(start[0], start[1]):
            if neighbor in graph:
                start = neighbor
                break
        else:
            return []  # Нет доступных путей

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
            # Получаем стоимость перехода
            move_cost = cost_map.get(neighbor, 1)

            # Рассчитываем новую стоимость пути
            new_cost = costs[current] + move_cost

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
        return best_paths[best_pos]  # Исключаем стартовую позицию

    return []  # Нет доступных путей


def get_speed(ant_type):
    """Возвращает скорость для каждого типа муравьев"""
    # 0: Worker, 1: Soldier, 2: Scout
    return {
        0: 5,  # Worker
        1: 4,  # Soldier
        2: 7  # Scout
    }.get(ant_type, 1)


from collections import deque
import math


def do_moves(arena, logs, mem):
    """Генерирует ходы для всех муравьев, используя тактику разведчика"""
    # Обновляем память из текущего состояния
    mem.update_from_arena(arena)

    moves = []

    # Для каждого муравья
    for ant in arena.get("ants", []):
        unit_id = ant["id"]
        ant_type = ant["type"]

        # Обновляем текущую позицию в памяти
        current_pos = (ant["q"], ant["r"])
        mem.update_unit_position(unit_id, current_pos)


        if ant_type == 0:
            f_kryt = strategia_sobir.kryt
            f_priyat = strategia_sobir.priyat
        if ant_type == 1:
            f_kryt = strategia_voin.kryt
            f_priyat = strategia_voin.priyat
        if ant_type == 2:
            f_kryt = strategia_razved.kryt
            f_priyat = strategia_razved.priyat
        # Находим цель для этого муравья
        target = strategia_razved.find_target(
            mem, unit_id, f_kryt, f_priyat)

        # Вычисляем путь
        path = move_unit(arena, mem, unit_id,
                         lambda x, y: f_kryt(mem, x, y),
                         lambda x, y: f_priyat(mem, x, y),
                        target)

        # Преобразуем путь в формат API
        api_path = [{"q": q, "r": r} for q, r in path]

        # Формируем команду перемещения
        moves.append({
            "ant": unit_id,
            "path": api_path
        })
    arena['moves'] = moves
    for i in moves:
        i['path'] = i['path'][1:]

    return moves