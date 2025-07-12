# Константы для настройки поведения
import math
from collections import deque

FRIEND_OCCUPIED_PENALTY = -1000.0 # Штраф за то, что клетка уже занята другом того же типа
ENEMY_OCCUPIED_PENALTY = -1000.0  # Штраф за то, что клетка уже занята врагом
EXPLORATION_BONUS = 5.0  # Бонус за исследование новых территорий
UNSEEN_PENALTY = -3.0  # Штраф за неизведанные клетки рядом
ACID_PENALTY = -7.0  # Штраф за кислоту
DIRT_PENALTY = -1.0  # Штраф за грязь (высокая стоимость ОП)
ENEMY_BASE_PENALTY = -3.0  # Штраф за приближение к вражеской базе
FOOD_BONUS = 2.0  # Бонус за еду
BASE_PENALTY = -2.0  # Штраф за нахождение на своей базе (неинтересно)
FRONTIER_BONUS = 3.0  # Бонус за "фронтирные" клетки (граница известного)
VISION_BONUS = 1.5  # Бонус за клетки с хорошим обзором
DISTANCE_WEIGHT = 0.3  # Коэффициент влияния расстояния на выбор цели


def kryt(mem, ant, x, y) -> float:
    """
    Оценивает стратегическую важность клетки для разведки:
    - Исследование неизвестных территорий
    - Расширение границ известного
    """
    score = 0.0

    # 1. Бонус за исследование неизведанных территорий
    last_seen = mem.last_seen.get((x, y))
    if last_seen is None:
        # Никогда не видели эту клетку - максимальный приоритет
        score += EXPLORATION_BONUS
    else:
        # Чем дольше не видели клетку, тем выше приоритет
        unseen_time = mem.current_turn - last_seen
        score += min(EXPLORATION_BONUS, unseen_time * 0.2)

    # 2. Штраф за неизведанные соседние клетки
    neighbors = mem.get_neighbors(x, y)
    unseen_neighbors = sum(1 for n in neighbors if n not in mem.last_seen)
    score += unseen_neighbors * UNSEEN_PENALTY

    # 3. Бонус за "фронтирные" клетки (граница между известным и неизвестным)
    if any(n in mem.last_seen for n in neighbors):
        score += FRONTIER_BONUS

    # 4. Бонус за хороший обзор
    tile_type = mem.get_tile_type(x, y)
    if tile_type == 5:  # Камни
        score += VISION_BONUS

    # 5. Штраф за занятость клетки
    if ((x, y) in mem.enemies):
        score += ENEMY_OCCUPIED_PENALTY
    if (x, y) in mem.ants and mem.ants[(x, y)]['type'] == 1:
        score += FRIEND_OCCUPIED_PENALTY

    return score


def priyat(mem, ant, x, y) -> float:
    """
    Оценивает непосредственную привлекательность клетки:
    - Безопасность
    - Ресурсы
    - Стоимость перемещения
    """
    score = 0.0
    pos = (x, y)

    # 1. Опасные территории
    tile_type = mem.get_tile_type(x, y)
    if tile_type == 4:  # Кислота
        score += ACID_PENALTY
    elif tile_type == 3:  # Грязь
        score += DIRT_PENALTY

    # 2. Вражеские территории
    if any(mem.hex_distance(x, y, base[0], base[1]) <= 3 for base in mem.enemy_bases):
        score += ENEMY_BASE_PENALTY

    # 3. Ресурсы
    if mem.get_food_info(x, y) is not None:
        score += FOOD_BONUS

    # 4. Своя база (неинтересно для разведки)
    if pos in mem.home_positions:
        score += BASE_PENALTY

    # 5. Избегаем врагов
    if any(mem.hex_distance(x, y, enemy[0], enemy[1]) <= 2 for enemy in mem.enemies):
        score += -2.0

    return score


def find_target(mem, ant, unit_id, kryt_func, priyat_func):
    """
    Находит лучшую цель для юнита на основе комбинации:
    - Крутости (kryt_func)
    - Привлекательности (priyat_func)
    - Расстояния до цели
    """
    # Получаем текущую позицию юнита
    start = mem.get_unit_position(unit_id)
    if start is None:
        return None

    # Инициализация
    best_score = -math.inf
    best_pos = None
    max_distance = 0

    # Собираем все известные клетки
    all_known_positions = set(mem.last_seen.keys())

    # Если нет известных клеток, возвращаем случайного соседа
    if not all_known_positions:
        neighbors = mem.get_neighbors(start[0], start[1])
        return neighbors[0] if neighbors else start

    # Вычисляем расстояние до всех клеток с помощью BFS
    distances = {}
    queue = deque([(start, 0)])
    visited = {start}

    while queue:
        (q, r), dist = queue.popleft()
        distances[(q, r)] = dist

        # Обновляем максимальное расстояние для нормализации
        if dist > max_distance:
            max_distance = dist

        # Добавляем соседей
        for neighbor in mem.get_neighbors(q, r):
            # Пропускаем камни и непроходимые территории
            tile_type = mem.get_tile_type(neighbor[0], neighbor[1])
            if tile_type == 5:  # Камни
                continue

            if neighbor in all_known_positions and neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, dist + 1))

    # Оцениваем каждую клетку
    for pos in all_known_positions:
        if pos not in distances:
            continue  # Пропускаем недостижимые клетки

        # Получаем расстояние (нормализованное от 0 до 1)
        dist = distances[pos]
        normalized_dist = dist / max(1, max_distance)

        # Вычисляем оценки
        k = kryt_func(mem, ant, pos[0], pos[1])
        p = priyat_func(mem, ant, pos[0], pos[1])

        # Комбинированная оценка с учетом расстояния
        score = (k + p) - DISTANCE_WEIGHT * normalized_dist

        # Обновляем лучшую цель
        if score > best_score:
            best_score = score
            best_pos = pos

    return best_pos if best_pos else start
