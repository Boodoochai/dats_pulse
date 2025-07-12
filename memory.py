class memory:
    pass

# Инициализация памяти в начале игры
def init_memory():
    return {
        "last_seen": {},  # {(q, r): last_turn}
        "tiles": {},  # {(q, r): tile_info}
        "food": {},  # {(q, r): amount}
        "enemies": set(),  # {(q, r)}
        "enemy_bases": set()  # {(q, r)} - предполагаемые позиции
    }

# Обновление памяти после каждого хода
def update_memory(mem, arena):
    current_turn = arena["turnNo"]

    # Обновляем информацию о клетках
    for tile in arena["map"]:
        pos = (tile["q"], tile["r"])
        mem["tiles"][pos] = tile
        mem["last_seen"][pos] = current_turn

    # Обновляем информацию о еде
    for food in arena["food"]:
        pos = (food["q"], food["r"])
        mem["food"][pos] = food["amount"]
        mem["last_seen"][pos] = current_turn

    # Обновляем информацию о врагах
    for enemy in arena["enemies"]:
        pos = (enemy["q"], enemy["r"])
        mem["enemies"].add(pos)
        mem["last_seen"][pos] = current_turn

    # Обновляем информацию о базах (если обнаружили)
    # В реальной игре мы не видим вражеские базы напрямую,
    # но можем предполагать по скоплению врагов и активности
    # Это можно улучшать в процессе игры
    # Здесь просто примерная реализация
    for enemy in arena["enemies"]:
        if enemy["type"] == 1:  # Рабочие
            mem["enemy_bases"].add((enemy["q"], enemy["r"]))