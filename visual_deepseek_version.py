import pygame
import math
import json
import random
from collections import deque

from normalize import normalize_coordinates
from test_version import AntProtocolClient

# Инициализация Pygame
pygame.init()
WIDTH, HEIGHT = 2500, 1200
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AntProtocol Visualizer - Fixed Hex Grid")
clock = pygame.time.Clock()

# Цвета
BACKGROUND = (15, 20, 30)
FOG_COLOR = (25, 30, 40, 240)
GRID_COLOR = (60, 70, 90)
TEXT_COLOR = (220, 220, 220)
PLAYER_COLOR = (70, 130, 230)
ENEMY_COLOR = (230, 70, 70)
FOOD_COLOR = (0, 200, 0)

# Цвета гексов
HEX_COLORS = {
    1: (180, 160, 140),  # anthill
    2: (200, 210, 220),  # plain
    3: (139, 69, 19),  # dirt
    4: (0, 180, 60, 180),  # acid
    5: (120, 120, 130),  # rock
    6: (80, 40, 140)  # home
}

# Параметры гексов
HEX_SIZE = 20  # Радиус гекса (расстояние от центра до вершины)


def draw_colored_text(surface, font, text, color_map, position):
    """
    Рисует текст с цветным выделением цифр согласно color_map
    color_map: словарь {цифра: цвет}
    """
    x, y = position
    current_text = ""
    current_color = TEXT_COLOR

    for char in text:
        if char.isdigit():
            # Если цифра, обрабатываем накопленный текст
            if current_text:
                text_surface = font.render(current_text, True, current_color)
                surface.blit(text_surface, (x, y))
                x += text_surface.get_width()
                current_text = ""

            # Рисуем цифру нужным цветом
            digit = int(char)
            color = color_map.get(digit, TEXT_COLOR)
            digit_surface = font.render(char, True, color)
            surface.blit(digit_surface, (x, y))
            x += digit_surface.get_width()
        else:
            # Накопление обычного текста
            current_text += char
            current_color = TEXT_COLOR

    # Рисуем оставшийся текст
    if current_text:
        text_surface = font.render(current_text, True, current_color)
        surface.blit(text_surface, (x, y))

class Hexagon:
    def __init__(self, q, r, hex_type=2):
        self.q = q  # Кубическая координата Q (столбец)
        self.r = r  # Кубическая координата R (строка)
        self.type = hex_type
        self.visible = False
        self.explored = False

    def get_pixel_coords(self):
        """Правильное преобразование кубических координат в пиксельные"""
        # Правильная формула для офсетных координат
        x = HEX_SIZE * math.sqrt(3) * (self.q + 0.5 * (self.r & 1))
        y = HEX_SIZE * 3 / 2 * self.r
        return WIDTH // 2 + x, HEIGHT // 2 + y

    def draw(self, surface, font):
        """Отрисовка гекса с правильной геометрией"""
        center_x, center_y = self.get_pixel_coords()
        points = []

        # Рассчитываем вершины шестиугольника
        for i in range(6):
            # Угол в радианах (60 градусов * i) с поворотом на 30 градусов
            angle_rad = math.radians(60 * i - 30)
            x = center_x + HEX_SIZE * math.cos(angle_rad)
            y = center_y + HEX_SIZE * math.sin(angle_rad)
            points.append((x, y))

        if self.visible:
            # Основной цвет гекса
            color = HEX_COLORS.get(self.type, HEX_COLORS[2])
            pygame.draw.polygon(surface, color, points)

            # Контур гекса
            pygame.draw.polygon(surface, GRID_COLOR, points, 1)

            # Подсветка муравейника
            if self.type == 1:
                inner_points = []
                for i in range(6):
                    angle_rad = math.radians(60 * i - 30)
                    x = center_x + HEX_SIZE * 0.7 * math.cos(angle_rad)
                    y = center_y + HEX_SIZE * 0.7 * math.sin(angle_rad)
                    inner_points.append((x, y))
                pygame.draw.polygon(surface, (255, 200, 200), inner_points, 3)

        # Для исследованных, но не видимых гексов
        elif self.explored:
            base_color = HEX_COLORS.get(self.type, HEX_COLORS[2])
            dark_color = tuple(max(0, c - 80) for c in base_color)
            pygame.draw.polygon(surface, dark_color, points)
            pygame.draw.polygon(surface, GRID_COLOR, points, 1)

        # Отображение координат для отладки
        if self.visible:
            coord_text = f"{self.q},{self.r}"
            text = font.render(coord_text, True, TEXT_COLOR)
            text_rect = text.get_rect(center=(center_x, center_y))
            surface.blit(text, text_rect)


class Ant:
    def __init__(self, data):
        self.q = data['q']
        self.r = data['r']
        self.id = data['id']
        self.health = data['health']
        self.type = data['type']
        self.food = data.get('food', {})
        self.type_colors = {
            0: (70, 130, 230),  # Worker: blue
            1: (230, 70, 70),  # Soldier: red
            2: (50, 200, 50),  # Scout: green
            3: (180, 50, 200)  # Other: purple
        }

    def get_pixel_coords(self):
        # Используем ту же логику, что и для гексов
        x = HEX_SIZE * math.sqrt(3) * (self.q + 0.5 * (self.r & 1))
        y = HEX_SIZE * 3 / 2 * self.r
        return WIDTH // 2 + x, HEIGHT // 2 + y

    def draw(self, surface):
        center_x, center_y = self.get_pixel_coords()

        # Тело юнита
        # pygame.draw.circle(surface, PLAYER_COLOR, (center_x, center_y), HEX_SIZE // 2)

        color = self.type_colors.get(self.type, (255, 255, 255))
        pygame.draw.circle(surface, color, (center_x, center_y), HEX_SIZE // 2)

        # Глаза
        pygame.draw.circle(surface, (255, 255, 255), (center_x - 8, center_y - 5), 5)
        pygame.draw.circle(surface, (255, 255, 255), (center_x + 8, center_y - 5), 5)
        pygame.draw.circle(surface, (0, 0, 0), (center_x - 8, center_y - 5), 2)
        pygame.draw.circle(surface, (0, 0, 0), (center_x + 8, center_y - 5), 2)

        # Рот
        pygame.draw.arc(surface, (0, 0, 0),
                        (center_x - 10, center_y, 20, 10), 0, math.pi, 2)

        # Полоска здоровья
        pygame.draw.rect(surface, (50, 50, 50),
                         (center_x - 20, center_y - 35, 40, 5))
        pygame.draw.rect(surface, (0, 200, 0),
                         (center_x - 20, center_y - 35, 40 * (self.health / 100), 5))


        # Рисуем метку типа
        ant_types = {0: "W", 1: "S", 2: "C", 3: "?"}
        font = pygame.font.SysFont(None, 24)

        # Выбираем цвет текста для контраста
        text_color = (30, 30, 30) if self.type in [0, 2] else (255, 255, 255)
        text = font.render(ant_types.get(self.type, "?"), True, text_color)
        text_rect = text.get_rect(center=(center_x, center_y + 20))
        surface.blit(text, text_rect)

        # Еда
        if self.food.get('amount', 0) > 0:
            pygame.draw.circle(surface, FOOD_COLOR, (center_x, center_y - 15), 6)


class Enemy:
    def __init__(self, data):
        self.q = data['q']
        self.r = data['r']
        self.health = data['health']
        self.type = data['type']
        self.food = data.get('food', {})

    def get_pixel_coords(self):
        # Используем ту же логику, что и для гексов
        x = HEX_SIZE * math.sqrt(3) * (self.q + 0.5 * (self.r & 1))
        y = HEX_SIZE * 3/2 * self.r
        return WIDTH // 2 + x, HEIGHT // 2 + y

    def draw(self, surface):
        center_x, center_y = self.get_pixel_coords()

        # Тело врага
        pygame.draw.circle(surface, ENEMY_COLOR, (center_x, center_y), HEX_SIZE // 2)

        # Глаза
        pygame.draw.circle(surface, (255, 255, 255), (center_x - 8, center_y - 5), 5)
        pygame.draw.circle(surface, (255, 255, 255), (center_x + 8, center_y - 5), 5)
        pygame.draw.circle(surface, (0, 0, 0), (center_x - 8, center_y - 5), 2)
        pygame.draw.circle(surface, (0, 0, 0), (center_x + 8, center_y - 5), 2)

        # Рот (злой)
        pygame.draw.line(surface, (0, 0, 0),
                         (center_x - 8, center_y + 5),
                         (center_x + 8, center_y + 5), 2)

        # Полоска здоровья
        pygame.draw.rect(surface, (50, 50, 50),
                         (center_x - 20, center_y - 35, 40, 5))
        pygame.draw.rect(surface, (0, 200, 0),
                         (center_x - 20, center_y - 35, 40 * (self.health / 100), 5))

        # Иконка типа
        ant_types = {1: "W", 2: "S", 3: "C"}
        font = pygame.font.SysFont(None, 24)
        text = font.render(ant_types.get(self.type, "?"), True, (255, 255, 255))
        text_rect = text.get_rect(center=(center_x, center_y + 20))
        surface.blit(text, text_rect)

        # Еда
        if self.food.get('amount', 0) > 0:
            pygame.draw.circle(surface, FOOD_COLOR, (center_x, center_y - 15), 6)


class Food:
    def __init__(self, data):
        self.q = data['q']
        self.r = data['r']
        self.amount = data['amount']
        self.type = data['type']

    def get_pixel_coords(self):
        # Используем ту же логику, что и для гексов
        x = HEX_SIZE * math.sqrt(3) * (self.q + 0.5 * (self.r & 1))
        y = HEX_SIZE * 3/2 * self.r
        return WIDTH // 2 + x, HEIGHT // 2 + y

    def draw(self, surface):
        center_x, center_y = self.get_pixel_coords()

        # Визуализация еды
        size = min(15, 5 + self.amount // 2)
        pygame.draw.circle(surface, FOOD_COLOR, (center_x, center_y), size)

        # Количество еды
        font = pygame.font.SysFont(None, 20)
        text = font.render(str(self.amount), True, (255, 255, 255))
        text_rect = text.get_rect(center=(center_x, center_y))
        surface.blit(text, text_rect)


class HexMap:
    def __init__(self, json_data=None):
        self.hexagons = {}
        self.ants = []
        self.enemies = []
        self.food = []
        self.home = []
        self.spot = None
        self.turn = 0
        self.score = 0
        self.next_turn = 0

        if json_data:
            self.load_from_json(json_data)
            self.update_visibility()

        self.moves = {}  # Словарь перемещений: {ant_id: [(q1, r1), (q2, r2), ...]}
        self.current_paths = {}  # Текущие пути для анимации
        self.animation_progress = 0  # Прогресс анимации (0-1)

    def hex_to_pixel(self, q, r):
        """Преобразование гексагональных координат (q, r) в пиксельные координаты"""
        x = HEX_SIZE * math.sqrt(3) * (q + 0.5 * (r & 1))
        y = HEX_SIZE * 3 / 2 * r
        return WIDTH // 2 + x, HEIGHT // 2 + y

    def load_from_json(self, json_data):
        """Загрузка данных из JSON в формате AntProtocol"""
        # Если данные имеют временную метку (из лога)
        json_data = normalize_coordinates(json_data)

        if "state" in json_data:
            json_data = json_data["state"]

        # Загрузка гексов
        self.hexagons = {}
        for tile_data in json_data['map']:
            q = tile_data['q']
            r = tile_data['r']
            self.hexagons[(q, r)] = Hexagon(q, r, tile_data['type'])

        # Загрузка муравьев
        self.ants = []
        for ant_data in json_data['ants']:
            self.ants.append(Ant(ant_data))

        # Загрузка врагов
        self.enemies = []
        for enemy_data in json_data['enemies']:
            self.enemies.append(Enemy(enemy_data))

        # Загрузка еды
        self.food = []
        for food_data in json_data['food']:
            self.food.append(Food(food_data))

        # Загрузка домашних гексов
        self.home = [(h['q'], h['r']) for h in json_data['home']]

        # Загрузка пятна
        self.spot = (json_data['spot']['q'], json_data['spot']['r'])

        # Дополнительная информация
        self.turn = json_data.get('turnNo', 0)
        self.score = json_data.get('score', 0)
        self.next_turn = json_data.get('nextTurnIn', 0)

        # Помечаем домашние гексы
        for q, r in self.home:
            if (q, r) in self.hexagons:
                self.hexagons[(q, r)].type = 6

        # Обновляем видимость
        self.update_visibility()
        self.moves = {}  # Словарь перемещений: {ant_id: [(q1, r1), (q2, r2), ...]}
        self.current_paths = {}  # Текущие пути для анимации
        self.animation_progress = 0  # Прогресс анимации (0-1)

        if "moves" in json_data:
            for move in json_data["moves"]:
                ant_id = move["ant"]
                path = []
                for pos in move["path"]:
                    path.append((pos["q"], pos["r"]))
                self.moves[ant_id] = path
                self.current_paths[ant_id] = path


    def update_visibility(self):
        """Обновление видимости гексов на основе позиции юнитов и пятна"""
        # Сначала сбрасываем видимость
        for hexagon in self.hexagons.values():
            hexagon.visible = False

        # Радиусы видимости
        ant_view_radius = 3
        spot_view_radius = 5

        # Видимость от муравьев
        for ant in self.ants:
            for hexagon in self.hexagons.values():
                distance = max(abs(hexagon.q - ant.q),
                               abs(hexagon.r - ant.r),
                               abs(-hexagon.q - hexagon.r + ant.q + ant.r))

                if distance <= ant_view_radius:
                    hexagon.visible = True
                    hexagon.explored = True

        # Видимость от пятна
        spot_q, spot_r = self.spot
        for hexagon in self.hexagons.values():
            distance = max(abs(hexagon.q - spot_q),
                           abs(hexagon.r - spot_r),
                           abs(-hexagon.q - hexagon.r + spot_q + spot_r))

            if distance <= spot_view_radius:
                hexagon.visible = True
                hexagon.explored = True

    def update_animation(self, delta):
        """Обновляет прогресс анимации"""
        self.animation_progress = min(1.0, self.animation_progress + delta * 2)

        # Если анимация завершена, сбрасываем прогресс
        if self.animation_progress >= 1.0:
            self.animation_progress = 0

    def draw(self, surface, font):
        """Отрисовка всей карты"""
        # Сортируем гексы для правильного порядка отрисовки
        hexagons = sorted(self.hexagons.values(),
                          key=lambda h: (-h.r, h.q))

        # Рисуем гексы
        for hexagon in hexagons:
            hexagon.draw(surface, font)

        # Рисуем еду
        for food_item in self.food:
            food_item.draw(surface)

        # Рисуем врагов
        for enemy in self.enemies:
            enemy.draw(surface)

        # Рисуем муравьев
        for ant in self.ants:
            ant.draw(surface)

        # Рисуем туман войны
        fog = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        fog.fill(FOG_COLOR)

        # Создаем "дырки" в тумане вокруг видимых гексов
        for hexagon in self.hexagons.values():
            if hexagon.visible:
                center_x, center_y = hexagon.get_pixel_coords()
                pygame.draw.circle(fog, (0, 0, 0, 0),
                                   (int(center_x), int(center_y)),
                                   int(HEX_SIZE * 1.2))

        surface.blit(fog, (0, 0))

        # Отображение информации
        info_text = [
            f"Turn: {self.turn} | Score: {self.score} | Next turn in: {self.next_turn:.1f}s",
            f"Ants: {len(self.ants)} | Enemies: {len(self.enemies)} | Food sources: {len(self.food)}",
            "Типы гексов:",
            "  1: Муравейник (anthill)",
            "  2: Равнина (plain)",
            "  3: Грязь (dirt)",
            "  4: Кислота (acid)",
            "  5: Камень (rock)",
            "  6: Дом (home)"
        ]

        info_height = len(info_text) * 25 + 10
        info_rect = pygame.Rect(WIDTH - 330, HEIGHT - info_height - 100, 340, info_height)
        pygame.draw.rect(surface, (30, 35, 45, 220), info_rect)
        pygame.draw.rect(surface, (80, 90, 110), info_rect, 1)

        for i, text in enumerate(info_text):
            text_surface = font.render(text, True, TEXT_COLOR)
            surface.blit(text_surface, (WIDTH - 310, HEIGHT - info_height + 10 + i * 25 - 100))

        # Отрисовка путей перемещения
        for ant_id, path in self.current_paths.items():
            if len(path) < 2:
                continue

            # Находим муравья
            ant = next((a for a in self.ants if a.id == ant_id), None)
            if not ant:
                continue

            # Рассчитываем текущую позицию в анимации
            total_segments = len(path) - 1
            progress = self.animation_progress * total_segments
            current_segment = min(total_segments - 1, int(progress))
            segment_progress = progress - current_segment

            # Получаем точки для текущего сегмента
            start_pos = self.hex_to_pixel(path[current_segment][0], path[current_segment][1])
            end_pos = self.hex_to_pixel(path[current_segment + 1][0], path[current_segment + 1][1])

            # Интерполируем позицию
            x = start_pos[0] + (end_pos[0] - start_pos[0]) * segment_progress
            y = start_pos[1] + (end_pos[1] - start_pos[1]) * segment_progress

            # Рисуем весь путь (бледным цветом)
            for i in range(len(path) - 1):
                start = self.hex_to_pixel(path[i][0], path[i][1])
                end = self.hex_to_pixel(path[i + 1][0], path[i + 1][1])
                pygame.draw.line(surface, (100, 100, 200, 100), start, end, 2)

            # Рисуем текущий сегмент (ярким цветом)
            if current_segment < len(path) - 1:
                segment_start = self.hex_to_pixel(path[current_segment][0], path[current_segment][1])
                segment_end = self.hex_to_pixel(path[current_segment + 1][0], path[current_segment + 1][1])
                pygame.draw.line(surface, (255, 255, 100), segment_start, segment_end, 3)

            # Рисуем маркер на текущей позиции
            pygame.draw.circle(surface, (255, 215, 0), (int(x), int(y)), 8)

            # Рисуем стрелку направления
            if segment_progress > 0.1:
                angle = math.atan2(end_pos[1] - start_pos[1], end_pos[0] - start_pos[0])
                arrow_x = x + math.cos(angle) * 15
                arrow_y = y + math.sin(angle) * 15

                # Рисуем стрелку
                pygame.draw.polygon(surface, (255, 100, 100), [
                    (arrow_x, arrow_y),
                    (arrow_x + math.cos(angle + 2.5) * 10, arrow_y + math.sin(angle + 2.5) * 10),
                    (arrow_x + math.cos(angle - 2.5) * 10, arrow_y + math.sin(angle - 2.5) * 10)
                ])


def generate_test_json(round_id = None):
    """Генерация тестовых данных в формате JSON"""
    # Создаем гексы
    map_data = []
    radius = 8
    for q in range(-radius, radius + 1):
        for r in range(-radius, radius + 1):
            s = -q - r
            if abs(s) <= radius:
                # Выбираем тип гекса по расстоянию от центра
                distance = max(abs(q), abs(r), abs(s))

                if distance == 0:
                    tile_type = 1
                elif distance < 3:
                    tile_type = 3
                elif distance < 6:
                    tile_type = random.choice([2, 2, 3, 5])
                else:
                    tile_type = random.choice([2, 5, 3, 4])

                map_data.append({"q": q, "r": r, "type": tile_type, "cost": 1})

    # Создаем муравьев
    ants = [
        {"q": 0, "r": 0, "id": "ant1", "health": 100, "type": 1, "food": {"amount": 0, "type": 0}},
        {"q": 1, "r": 0, "id": "ant2", "health": 80, "type": 2, "food": {"amount": 2, "type": 1}},
        {"q": -1, "r": 1, "id": "ant3", "health": 90, "type": 3, "food": {"amount": 0, "type": 0}}
    ]

    # Создаем врагов
    enemies = [
        {"q": 3, "r": -2, "health": 70, "type": 1, "attack": 10, "food": {"amount": 1, "type": 1}},
        {"q": -2, "r": 3, "health": 100, "type": 2, "attack": 15, "food": {"amount": 0, "type": 0}}
    ]

    # Создаем еду
    food = [
        {"q": 2, "r": 1, "amount": 5, "type": 1},
        {"q": -1, "r": -1, "amount": 3, "type": 2},
        {"q": 0, "r": 3, "amount": 8, "type": 3}
    ]

    # Домашние гексы
    home = [{"q": 0, "r": 0}, {"q": 1, "r": 0}]

    test_data = {
        "ants": ants,
        "enemies": enemies,
        "food": food,
        "home": home,
        "map": map_data,
        "nextTurnIn": random.uniform(1.0, 10.0),
        "score": random.randint(0, 1000),
        "spot": {"q": 0, "r": 0},
        "turnNo": random.randint(1, 100)
    }
    if round_id:
        test_data['round_info'] = f"Тестовые данные для раунда: {round_id}"

    test_data["moves"] = [
        {
            "ant": "ant1",
            "path": [
                {"q": 0, "r": 0},
                {"q": 1, "r": 0},
                {"q": 2, "r": 0}
            ]
        },
        {
            "ant": "ant2",
            "path": [
                {"q": 1, "r": 0},
                {"q": 1, "r": -1},
                {"q": 0, "r": -1}
            ]
        },
        {
            "ant": "ant3",
            "path": [
                {"q": -1, "r": 1},
                {"q": -1, "r": 0},
                {"q": 0, "r": 0}
            ]
        }
    ]

    return test_data


# client = AntProtocolClient("7cb1df6c-f361-4c57-b833-bf2e96d95268", production=False)
# reg_info = client.register()
# # Создание объектов
# font = pygame.font.SysFont(None, 24)
# test_data = client.get_arena()
# hex_map = HexMap(test_data)
#
# # Основной игровой цикл
#
#
# running = True
# while running:
#     for event in pygame.event.get():
#         if event.type == pygame.QUIT:
#             running = False
#         elif event.type == pygame.KEYDOWN:
#             # Генерация нового состояния
#             if event.key == pygame.K_SPACE:
#                 test_data = generate_test_json()
#                 hex_map = HexMap(test_data)
#             # Сброс к первоначальному состоянию
#             elif event.key == pygame.K_r:
#                 hex_map = HexMap(test_data)
#
#     # Отрисовка
#     screen.fill(BACKGROUND)
#     hex_map.draw(screen, font)
#
#     pygame.display.flip()
#     clock.tick(60)
#
# pygame.quit()