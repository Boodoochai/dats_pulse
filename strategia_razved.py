# Константы для настройки поведения
import math
from collections import deque

# Штраф за то, что клетка уже занята другом того же типа
FRIEND_OCCUPIED_PENALTY = -100.0
ENEMY_OCCUPIED_PENALTY = -100.0  # Штраф за то, что клетка уже занята врагом
EXPLORATION_BONUS = 5.0  # Бонус за исследование новых территорий
UNSEEN_PENALTY = -3.0  # Штраф за неизведанные клетки рядом
ACID_PENALTY = -100.0  # Штраф за кислоту
DIRT_PENALTY = -1.0  # Штраф за грязь (высокая стоимость ОП)
ENEMY_BASE_PENALTY = -3.0  # Штраф за приближение к вражеской базе
FOOD_BONUS = 270.0  # Бонус за еду
BASE_PENALTY = -2.0  # Штраф за нахождение на своей базе (неинтересно)
FRONTIER_BONUS = 3.0  # Бонус за "фронтирные" клетки (граница известного)
VISION_BONUS = 1.5  # Бонус за клетки с хорошим обзором

DISTANCE_WEIGHT = 0.3  # Коэффициент влияния расстояния на выбор цели
MAX_FOOD_CAPACITY = 2  # Максимальная вместимость муравья
HOME_BONUS = 50.0      # Бонус за клетку улья
# FOOD_BONUS = 10.0       # Базовый бонус за еду
SAME_FOOD_BONUS = 315.0  # Бонус за еду того же типа
PREFERRED_FOOD_BONUS = 315.0  # Бонус за предпочитаемые типы еды
PATH_TO_HOME_BONUS = 20.0   # Бонус за приближение к улью
# ENEMY_OCCUPIED_PENALTY = -50.0  # Штраф за врага в клетке
NEAR_ENEMY_PENALTY = -20.0     # Штраф за врага рядом

# Обновленные константы для коридоров
ENTRANCE_CORRIDOR_PENALTY = -15.0  # Уменьшенный штраф
EXIT_CORRIDOR_PENALTY = -12.0      # Уменьшенный штраф
ENTRANCE_FULL_BONUS = 25.0         # Увеличенный бонус
EXIT_EMPTY_BONUS = 20.0            # Новый бонус для пустых муравьев
CORRIDOR_OCCUPANCY_PENALTY = -50.0  # Штраф за занятость клетки в коридоре

# Предпочитаемые типы еды (можно настроить)
PREFERRED_FOOD_TYPES = [1, 2]  # Пример: ягоды и грибы
# Обновленные константы для коридоров
# ENTRANCE_CORRIDOR_PENALTY = -15.0
# EXIT_CORRIDOR_PENALTY = -12.0
# ENTRANCE_FULL_BONUS = 25.0
# EXIT_EMPTY_BONUS = 20.0
# CORRIDOR_OCCUPANCY_PENALTY = -10.0


def get_main_home(mem):
    """Возвращает главный улей (первый в списке)"""
    for i in mem.home_positions:
        return i
    return None


def get_entrance_corridor(home_pos):
    """Возвращает клетки входного коридора (вертикаль вверх) относительно главного улья"""
    if not home_pos:
        return []

    q, r = home_pos
    corridor = []
    for i in range(1, CORRIDOR_LENGTH + 1):
        corridor.append((q, r - i))  # Движение вверх
    return corridor


def get_exit_corridor(home_pos):
    """Возвращает клетки выходного коридора (вертикаль вниз) относительно главного улья"""
    if not home_pos:
        return []

    q, r = home_pos
    corridor = []
    for i in range(1, CORRIDOR_LENGTH + 1):
        corridor.append((q, r + i))  # Движение вниз
    return corridor


def priyat(mem, ant, x, y) -> float:
    """
    Оценивает непосредственную привлекательность клетки:
    - Безопасность
    - Ресурсы
    - Стоимость перемещения
    - Единая система коридоров относительно главного улья
    """
    score = 0.0
    pos = (x, y)
    ant_type = ant.get('type', 0)
    has_food = ant.get('food', {}).get('amount', 0) > 0
    is_full = ant.get('food', {}).get('amount', 0) >= MAX_FOOD_CAPACITY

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
    if not has_food and mem.get_food_info(x, y) is not None:
        score += FOOD_BONUS

    # 4. Своя база
    if pos in mem.home_positions:
        if not has_food and not is_full:
            score += BASE_PENALTY

    # 5. Избегаем врагов
    if any(mem.hex_distance(x, y, enemy[0], enemy[1]) <= 2 for enemy in mem.enemies):
        score += -2.0

    # 6. Единая система коридоров относительно главного улья
    main_home = get_main_home(mem)
    if main_home and ant_type == 0:  # Только для воркеров
        entrance_corridor = get_entrance_corridor(main_home)
        exit_corridor = get_exit_corridor(main_home)

        in_entrance = pos in entrance_corridor
        in_exit = pos in exit_corridor

        # Правила для входного коридора (к улью)
        if in_entrance:
            if has_food:
                # Бонус за движение с едой к улью
                score += ENTRANCE_FULL_BONUS
            else:
                # Штраф за нахождение без еды на пути к улью
                score += ENTRANCE_CORRIDOR_PENALTY

        # Правила для выходного коридора (от улья)
        if in_exit:
            if not has_food:
                # Бонус за движение без еды от улья
                # score += EXIT_EMPTY_BONUS
                pass
            else:
                # Штраф за нахождение с едой на пути от улья
                score += EXIT_CORRIDOR_PENALTY

        # Штраф за занятость клетки в коридоре
        if (in_entrance or in_exit) and pos in mem.ants:
            score += CORRIDOR_OCCUPANCY_PENALTY

    return score


def kryt(mem, ant, x, y) -> float:
    """
    Оценивает стратегическую важность клетки для собирателя (Worker)
    """
    score = 0.0
    cell_pos = (x, y)
    ant_id = ant['id']
    main_home = get_main_home(mem)

    # 1. Состояние муравья
    has_food = ant.get('food', {}).get('amount', 0) > 0
    food_type = ant.get('food', {}).get('type', None)
    is_full = ant.get('food', {}).get('amount', 0) >= MAX_FOOD_CAPACITY

    # 2. Если муравей полностью загружен едой
    if main_home:
        dist = distance(cell_pos, main_home)

        if is_full:
            # Бонус за движение к улью
            score += PATH_TO_HOME_BONUS / (dist + 1) * 100

            # Штраф за нахождение в выходном коридоре
            if cell_pos in get_exit_corridor(main_home):
                score += EXIT_CORRIDOR_PENALTY
        else:
            score += PATH_TO_HOME_BONUS * (dist + 1)

        # 3. Если у муравья нет еды
    elif not has_food:
        # Штраф за нахождение во входном коридоре
        if main_home and cell_pos in get_entrance_corridor(main_home):
            score += ENTRANCE_CORRIDOR_PENALTY
        # Максимальный приоритет - клетки с едой
        if cell_pos in mem.food:
            food_amount = mem.food[cell_pos]['amount']
            food_type = mem.food[cell_pos]['type']

            # Бонус пропорционален количеству еды
            score += FOOD_BONUS * food_amount

            # Дополнительный бонус за "свои" типы еды
            if food_type in PREFERRED_FOOD_TYPES:
                score += PREFERRED_FOOD_BONUS * food_amount

        # Штраф за нахождение во входном коридоре
        for home in mem.home_positions:
            if cell_pos in get_entrance_corridor(home):
                score += ENTRANCE_CORRIDOR_PENALTY / 2

    # 4. Если у муравья есть еда, но он не полон
    elif has_food and not is_full:
        # Приоритет только клеткам с едой того же типа
        if cell_pos in mem.food and mem.food[cell_pos]['type'] == food_type:
            food_amount = mem.food[cell_pos]['amount']
            score += SAME_FOOD_BONUS * food_amount

    # 5. Штрафы за опасности
    # Штраф за врагов в клетке
    if cell_pos in mem.enemies:
        score += ENEMY_OCCUPIED_PENALTY

    # Штраф за врагов поблизости
    for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (-1, -1)]:
        neighbor = (x + dx, y + dy)
        if neighbor in mem.enemies:
            score += NEAR_ENEMY_PENALTY

    # Штраф за своих муравьев в клетке
    if cell_pos in mem.ants and mem.ants[cell_pos]['id'] != ant_id:
        # Особенно сильный штраф вблизи улья
        if any(distance(cell_pos, home) < 3 for home in mem.home_positions):
            score += FRIEND_OCCUPIED_PENALTY * 2
        else:
            score += FRIEND_OCCUPIED_PENALTY

    # 6. Бонус за путь к цели
    if mem.home:
        closest_home = min(mem.home, key=lambda h: distance(cell_pos, h))
        dist_to_home = distance(cell_pos, closest_home)
        if is_full:
            score += PATH_TO_HOME_BONUS / (dist_to_home + 1)
      #  else:
      #      score += PATH_TO_HOME_BONUS * (dist_to_home + 1)

    return score
# Вспомогательная функция для расстояния


def distance(pos1, pos2):
    q1, r1 = pos1
    q2, r2 = pos2
    return max(abs(q1 - q2), abs(r1 - r2), abs(-q1 - r1 + q2 + r2))

# Новые константы для коридоров


CORRIDOR_LENGTH = 5


def get_entrance_corridor(home_pos):
    """Возвращает клетки входного коридора (вертикаль вверх)"""
    q, r = home_pos
    corridor = []
    for i in range(1, CORRIDOR_LENGTH + 1):
        corridor.append((q, r - i))  # Движение вверх
    return corridor


def get_exit_corridor(home_pos):
    """Возвращает клетки выходного коридора (вертикаль вниз)"""
    q, r = home_pos
    corridor = []
    for i in range(1, CORRIDOR_LENGTH + 1):
        corridor.append((q, r + i))  # Движение вниз
    return corridor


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
        score = (k + p * 0.7) - DISTANCE_WEIGHT * normalized_dist

        # Обновляем лучшую цель
        if score > best_score:
            best_score = score
            best_pos = pos

    return best_pos if best_pos else start
