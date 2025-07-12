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
        values[pos] = priyat(ant, pos[0], pos[1]) + kryt(ant, pos[0], pos[1])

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


import heapq
import math
from collections import defaultdict


def find_path(start, target, graph, values, cost_map, max_cost, mem):
    """
    Находит оптимальный путь с помощью модифицированного алгоритма Дейкстры
    с учетом значений клеток и ограничения по стоимости.
    Возвращает путь без стартовой позиции.
    """
    # Инициализация структур данных
    best_scores = defaultdict(lambda: -math.inf)
    prev = {}
    costs = {}
    visited = set()

    # Проверяем, что стартовая позиция доступна
    if start not in graph:
        # Если стартовая позиция не в графе, ищем ближайшую доступную
        for neighbor in mem.get_neighbors(start[0], start[1]):
            if neighbor in graph:
                start = neighbor
                break
        else:
            return []  # Нет доступных путей

    # Начальная позиция
    best_scores[start] = values.get(start, 0)
    costs[start] = 0
    prev[start] = None

    # Очередь с приоритетом (приоритет = -score, чтобы heapq работал как max-heap)
    queue = [(-best_scores[start], start)]
    heapq.heapify(queue)

    best_final_score = -math.inf
    best_final_node = None

    while queue:
        # Извлекаем узел с наивысшим score (из-за отрицательного приоритета)
        neg_score, current = heapq.heappop(queue)
        current_score = -neg_score

        if current in visited:
            continue
        visited.add(current)

        # Если достигли цели, запоминаем как возможный результат
        if current == target:
            if current_score > best_final_score:
                best_final_score = current_score
                best_final_node = current

        # Перебираем соседей
        for neighbor in graph.get(current, []):
            if neighbor in visited:
                continue

            # Получаем стоимость перехода
            move_cost = cost_map.get(neighbor, 1)
            new_cost = costs[current] + move_cost

            # Проверяем ограничение по стоимости
            if new_cost > max_cost:
                continue

            # Рассчитываем новое значение пути
            neighbor_value = values.get(neighbor, 0)
            new_score = current_score + neighbor_value

            # Если нашли лучший путь или более дешевый путь с тем же score
            if new_score > best_scores.get(neighbor, -math.inf) or (
                    math.isclose(new_score, best_scores.get(neighbor, -math.inf)) and
                    new_cost < costs.get(neighbor, math.inf)):
                best_scores[neighbor] = new_score
                costs[neighbor] = new_cost
                prev[neighbor] = current

                # Добавляем в очередь с новым приоритетом
                heapq.heappush(queue, (-new_score, neighbor))

    # Восстанавливаем путь до цели или лучшей достижимой точки
    path = []
    node = target if best_final_node is not None else None

    # Если не достигли цели, ищем узел с максимальным score
    if node is None and best_scores:
        # Находим узел с максимальным значением в пределах стоимости
        reachable_nodes = [node for node, cost in costs.items() if cost <= max_cost]
        if reachable_nodes:
            node = max(reachable_nodes, key=lambda n: best_scores[n])

    # Восстанавливаем путь от конечного узла к старту
    while node is not None:
        path.append(node)
        node = prev.get(node, None)

    # Разворачиваем путь (от старта к цели)
    path.reverse()

    return path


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
            f_kryt = strategia_sobir.kryt_sobir
            f_priyat = strategia_sobir.priyat
            target = strategia_sobir.find_target(
                mem, ant, unit_id, f_kryt, f_priyat)
        if ant_type == 1:
            f_kryt = strategia_voin.kryt
            f_priyat = strategia_voin.priyat
            target = strategia_voin.find_target(
                mem, ant, unit_id, f_kryt, f_priyat)
        if ant_type == 2:
            f_kryt = strategia_razved.kryt
            f_priyat = strategia_razved.priyat
        # Находим цель для этого муравья
            target = strategia_razved.find_target(
                mem, ant, unit_id, f_kryt, f_priyat)

        # Вычисляем путь
        path = move_unit(arena, mem, unit_id,
                         lambda ant, x, y: f_kryt(mem, ant, x, y),
                         lambda ant, x, y: f_priyat(mem, ant, x, y),
                        target)

        # Преобразуем путь в формат API
        api_path = [{"q": q, "r": r} for q, r in path]

        # Формируем команду перемещения
        if ant['type'] == 0:
            api_path = api_path[:5]
        if ant['type'] == 1:
            api_path = api_path[:4]
        if ant['type'] == 2:
            api_path = api_path[:7]
        moves.append({
            "ant": unit_id,
            "path": api_path
        })
    arena['moves'] = moves
    for i in moves:
        i['path'] = i['path'][1:]

    return moves