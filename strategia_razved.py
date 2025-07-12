# Константы для настройки поведения
EXPLORATION_BONUS = 5.0  # Бонус за исследование новых территорий
UNSEEN_PENALTY = -3.0  # Штраф за неизведанные клетки рядом
ACID_PENALTY = -4.0  # Штраф за кислоту
DIRT_PENALTY = -1.0  # Штраф за грязь (высокая стоимость ОП)
ENEMY_BASE_PENALTY = -3.0  # Штраф за приближение к вражеской базе
FOOD_BONUS = 2.0  # Бонус за еду
BASE_PENALTY = -2.0  # Штраф за нахождение на своей базе (неинтересно)
FRONTIER_BONUS = 3.0  # Бонус за "фронтирные" клетки (граница известного)
VISION_BONUS = 1.5  # Бонус за клетки с хорошим обзором


def kryt(arena, logs, mem, x, y, unit) -> float:
    """
    Оценивает стратегическую важность клетки для разведки:
    - Исследование неизвестных территорий
    - Расширение границ известного
    """
    score = 0.0
    current_turn = arena["turnNo"]

    # 1. Бонус за исследование неизведанных территорий
    last_seen = mem["last_seen"].get((x, y))
    if last_seen is None:
        # Никогда не видели эту клетку - максимальный приоритет
        score += EXPLORATION_BONUS
    else:
        # Чем дольше не видели клетку, тем выше приоритет
        unseen_time = current_turn - last_seen
        score += min(EXPLORATION_BONUS, unseen_time * 0.2)

    # 2. Штраф за неизведанные соседние клетки
    neighbors = get_hex_neighbors(x, y)
    unseen_neighbors = sum(1 for n in neighbors if mem["last_seen"].get(n) is None)
    score += unseen_neighbors * UNSEEN_PENALTY

    # 3. Бонус за "фронтирные" клетки (граница между известным и неизвестным)
    if any(mem["last_seen"].get(n) is not None for n in neighbors):
        score += FRONTIER_BONUS

    # 4. Бонус за хороший обзор
    if has_good_vision(x, y, arena, mem):
        score += VISION_BONUS

    return score


def priyat(arena, logs, mem, x, y, unit) -> float:
    """
    Оценивает непосредственную привлекательность клетки:
    - Безопасность
    - Ресурсы
    - Стоимость перемещения
    """
    score = 0.0

    # 1. Опасные территории
    tile_type = get_tile_type(x, y, arena, mem)
    if tile_type == 4:  # Кислота
        score += ACID_PENALTY
    elif tile_type == 3:  # Грязь
        score += DIRT_PENALTY

    # 2. Вражеские территории
    if near_enemy_base(x, y, mem):
        score += ENEMY_BASE_PENALTY

    # 3. Ресурсы
    if has_food(x, y, arena, mem):
        score += FOOD_BONUS

    # 4. Своя база (неинтересно для разведки)
    if is_own_base(x, y, arena):
        score += BASE_PENALTY

    # 5. Избегаем врагов
    if near_enemies(x, y, mem, 2):  # В радиусе 2 гексов
        score += -2.0

    return score


# Вспомогательные функции
def get_hex_neighbors(q, r):
    """Возвращает соседние гексы"""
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


def get_tile_type(q, r, arena, mem):
    """Возвращает тип гекса"""
    # Сначала проверяем текущую арену
    for tile in arena["map"]:
        if tile["q"] == q and tile["r"] == r:
            return tile["type"]

    # Затем проверяем память
    if (q, r) in mem["tiles"]:
        return mem["tiles"][(q, r)]["type"]

    return None  # Неизвестный тип


def has_food(q, r, arena, mem):
    """Проверяет наличие еды на клетке"""
    # В текущем состоянии
    for food in arena["food"]:
        if food["q"] == q and food["r"] == r and food["amount"] > 0:
            return True

    # В памяти
    if (q, r) in mem["food"] and mem["food"][(q, r)] > 0:
        return True

    return False


def near_enemies(q, r, mem, radius=1):
    """Проверяет наличие врагов поблизости"""
    for eq, er in mem["enemies"]:
        distance = hex_distance(q, r, eq, er)
        if distance <= radius:
            return True
    return False


def near_enemy_base(q, r, mem):
    """Проверяет близость к вражеской базе"""
    for base in mem["enemy_bases"]:
        distance = hex_distance(q, r, base[0], base[1])
        if distance <= 3:  # В радиусе 3 гексов
            return True
    return False


def is_own_base(q, r, arena):
    """Проверяет, является ли клетка своей базой"""
    for home in arena["home"]:
        if home["q"] == q and home["r"] == r:
            return True
    return False


def has_good_vision(q, r, arena, mem):
    """Проверяет, хороший ли обзор с клетки"""
    # Клетки на возвышенностях (например, каменистые) дают лучший обзор
    tile_type = get_tile_type(q, r, arena, mem)
    return tile_type == 5  # Камни


def hex_distance(q1, r1, q2, r2):
    """Вычисляет расстояние между гексами"""
    s1 = -q1 - r1
    s2 = -q2 - r2
    return max(abs(q1 - q2), abs(r1 - r2), abs(s1 - s2))


