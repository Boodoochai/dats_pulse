class Memory:
    def __init__(self):
        # Последний ход, когда видели каждую клетку: {(q, r): turn_no}
        self.last_seen = {}

        # Информация о клетках: {(q, r): {'type': tile_type, 'cost': cost}}
        self.tiles = {}
        self.home = set()

        # Ресурсы на клетках: {(q, r): {'type': food_type, 'amount': amount}}
        self.food = {}

        # Позиции врагов: {(q, r)}
        self.enemies = set()

        # Предполагаемые позиции вражеских баз: {(q, r)}
        self.enemy_bases = set()

        # Цели юнитов: {unit_id: (target_q, target_r)}
        self.unit_targets = {}

        # История перемещений: {unit_id: [(q, r), ...]}
        self.movement_history = {}

        # Обнаруженные вражеские муравейники: {(q, r)}
        self.enemy_anthills = set()

        # Исследованные кислотные зоны: {(q, r)}
        self.acid_zones = set()

        # Текущий ход (обновляется при каждом обновлении)
        self.current_turn = 0

        # Муравьи по координатам
        self.ants = {}

    def update_from_arena(self, arena):
        """Обновляет память на основе текущего состояния арены"""
        self.current_turn = arena.get("turnNo", 0)
        for i in arena["home"]:
            self.home.add((i['q'], i['r']))

        # Обновляем информацию о клетках
        for tile in arena.get("map", []):
            pos = (tile['q'], tile['r'])
            self.tiles[pos] = {
                'type': tile['type'],
                'cost': tile.get('cost', 1)
            }
            self.last_seen[pos] = self.current_turn

            # Запоминаем кислотные зоны
            if tile['type'] == 4:  # Кислота
                self.acid_zones.add(pos)

        # cur_used = set()
        #
        # for i in arena["ants"]:
        #     cur_used.add((i['p'], i['r']))

        self.food.clear()
        # Обновляем информацию о еде
        for food in arena.get("food", []):
            pos = (food['q'], food['r'])
            self.food[pos] = {
                'type': food['type'],
                'amount': food['amount']
            }
            self.last_seen[pos] = self.current_turn

        self.enemies.clear()
        # Обновляем информацию о врагах
        self.enemies.clear()
        for enemy in arena.get("enemies", []):
            pos = (enemy['q'], enemy['r'])
            self.enemies.add(pos)
            self.last_seen[pos] = self.current_turn

            # Предполагаем вражеские базы по скоплению рабочих
            if enemy.get('type') == 0:  # Рабочие
                self.enemy_bases.add(pos)

        self.home.clear()
        # Обновляем домашние позиции
        self.home_positions = set()
        for home in arena.get("home", []):
            self.home_positions.add((home['q'], home['r']))

        # Обновляем позиции вражеских баз
        self.enemy_bases = set()
        for enemy in arena.get("enemies", []):
            # Предполагаем вражеские базы по скоплению рабочих
            if enemy.get('type') == 0:  # Рабочие
                self.enemy_bases.add((enemy['q'], enemy['r']))

        # записываем по координатам информацию о муравьях
        self.ants.clear()
        for ant in arena['ants']:
            self.ants[(ant['q'], ant['r'])] = ant

    def update_unit_position(self, unit_id, position):
        """Обновляет позицию юнита и его историю перемещений"""
        q, r = position

        # Обновляем историю перемещений
        if unit_id not in self.movement_history:
            self.movement_history[unit_id] = []
        self.movement_history[unit_id].append((q, r))

        # Ограничиваем историю последними 10 позициями
        if len(self.movement_history[unit_id]) > 10:
            self.movement_history[unit_id] = self.movement_history[unit_id][-10:]

        # Помечаем клетку как исследованную
        self.last_seen[(q, r)] = self.current_turn

    def set_unit_target(self, unit_id, target):
        """Устанавливает цель для юнита"""
        self.unit_targets[unit_id] = target

    def get_unit_target(self, unit_id):
        """Возвращает текущую цель юнита"""
        return self.unit_targets.get(unit_id)

    def get_unseen_neighbors(self, pos):
        """Возвращает непросмотренных соседей для позиции"""
        q, r = pos
        neighbors = self.get_neighbors(q, r)
        return [n for n in neighbors if n not in self.last_seen]

    def get_neighbors(self, q, r):
        """Возвращает соседние гексы для позиции"""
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

    def get_tile_type(self, q, r):
        """Возвращает тип гекса из памяти"""
        pos = (q, r)
        if pos in self.tiles:
            return self.tiles[pos]['type']
        return None

    def get_food_info(self, q, r):
        """Возвращает информацию о еде на клетке"""
        return self.food.get((q, r))

    def is_dangerous(self, q, r):
        """Проверяет, является ли позиция опасной"""
        pos = (q, r)
        return pos in self.acid_zones or pos in self.enemies

    def get_frontier_cells(self):
        """Возвращает клетки на границе исследованной территории"""
        frontier = set()
        for pos in self.last_seen:
            for neighbor in self.get_neighbors(*pos):
                if neighbor not in self.last_seen:
                    frontier.add(pos)
                    break
        return frontier

    def get_least_recently_seen(self, max_distance=10):
        """Возвращает наименее недавно просмотренные клетки в пределах расстояния"""
        # Фильтруем клетки, которые видели не позже текущего хода - max_distance
        threshold = self.current_turn - max_distance
        return [pos for pos, last_turn in self.last_seen.items()
                if last_turn <= threshold]

    def get_unit_position(self, unit_id):
        """Возвращает текущую позицию юнита из истории"""
        if unit_id in self.movement_history and self.movement_history[unit_id]:
            return self.movement_history[unit_id][-1]
        return None

    def hex_distance(self, q1, r1, q2, r2):
        """Вычисляет расстояние между гексами"""
        s1 = -q1 - r1
        s2 = -q2 - r2
        return max(abs(q1 - q2), abs(r1 - r2), abs(s1 - s2))