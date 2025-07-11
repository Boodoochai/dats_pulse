import pygame
import math

WIDTH, HEIGHT = 1000, 800
FPS = 60
HEX_SIZE = 30
PADDING = 40  # отступ от краёв

TILE_COLORS = {
    1: (180, 220, 255),  # ant spot
    2: (200, 255, 200),  # plain
    3: (210, 180, 140),  # dirt
    4: (255, 100, 100),  # acid
    5: (120, 120, 120),  # rock
    0: (240, 240, 240),  # unknown/default
}

ANT_COLORS = {
    "player-1": (0, 0, 0),
    "player-2": (255, 0, 0),
    "player-3": (0, 0, 255),
    "player-4": (0, 128, 0),
}

FOOD_COLOR = (255, 215, 0)

def axial_to_pixel(q, r, hex_size, offset_q, offset_r):
    adj_q = q - offset_q
    adj_r = r - offset_r
    x = hex_size * math.sqrt(3) * (adj_q + adj_r / 2) + PADDING
    y = hex_size * 3/2 * adj_r + PADDING
    return (int(x), int(y))


def draw_hex(surface, color, center, hex_size):
    cx, cy = center
    points = []
    for i in range(6):
        angle = math.pi / 3 * i + math.pi / 6
        x = cx + hex_size * math.cos(angle)
        y = cy + hex_size * math.sin(angle)
        points.append((x, y))
    pygame.draw.polygon(surface, color, points)
    pygame.draw.polygon(surface, (0, 0, 0), points, 2)

def draw_ant(surface, center, player_id):
    color = ANT_COLORS.get(player_id, (0, 0, 0))
    pygame.draw.circle(surface, color, center, HEX_SIZE // 3)

def draw_food(surface, center, amount):
    radius = HEX_SIZE // 5 + min(amount, 10)
    pygame.draw.circle(surface, FOOD_COLOR, center, radius)

def draw_arena(arena_data: dict):
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("AntProtocol Arena Visualizer")
    clock = pygame.time.Clock()

    map_tiles = arena_data.get("map", [])
    ants = arena_data.get("ants", [])
    food = arena_data.get("food", [])
    tick = arena_data.get("tick", 0)

    # определим границы карты
    qs = [tile['q'] for tile in map_tiles]
    rs = [tile['r'] for tile in map_tiles]

    if not qs or not rs:
        print("Пустая карта")
        return

    min_q, max_q = min(qs), max(qs)
    min_r, max_r = min(rs), max(rs)

    offset_q = min_q
    offset_r = min_r

    running = True
    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        screen.fill((255, 255, 255))
        pygame.display.set_caption(f"Arena Visualizer — Tick {tick}")

        # тайлы
        for tile in map_tiles:
            q, r = tile["q"], tile["r"]
            tile_type = tile.get("type", 0)
            color = TILE_COLORS.get(tile_type, TILE_COLORS[0])
            center = axial_to_pixel(q, r, HEX_SIZE, offset_q, offset_r)
            draw_hex(screen, color, center, HEX_SIZE)

        # еда
        for f in food:
            q, r = f["q"], f["r"]
            amount = f.get("amount", 1)
            center = axial_to_pixel(q, r, HEX_SIZE, offset_q, offset_r)
            draw_food(screen, center, amount)

        # муравьи
        for ant in ants:
            q, r = ant["q"], ant["r"]
            pid = ant.get("playerId", "player-unknown")
            center = axial_to_pixel(q, r, HEX_SIZE, offset_q, offset_r)
            draw_ant(screen, center, pid)

        pygame.display.flip()

    pygame.quit()
