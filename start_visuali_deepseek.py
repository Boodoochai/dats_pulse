import time

import pygame

from dats_pulse.load_game_state import load_game_log
from dats_pulse.save_game_state import save_game_state
from dats_pulse.visual_deepseek_version import WIDTH, HEIGHT, generate_test_json, HexMap, BACKGROUND, TEXT_COLOR


pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("AntProtocol Visualizer - Replay Mode")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 24)

# Загрузка лога игры
game_log = load_game_log()

if not game_log:
    print("Создаю тестовые данные...")
    test_data = generate_test_json()
    save_game_state(test_data)
    game_log = load_game_log()

current_index = len(game_log) - 1  # Начинаем с последнего состояния
print(current_index)
hex_map = HexMap(game_log[current_index]) if game_log else None

# Статистика воспроизведения
replay_speed = 1.0  # Скорость воспроизведения (состояний в секунду)
last_update = time.time()
auto_play = False

running = True
while running:
    current_time = time.time()

    # Автоматическое воспроизведение
    if auto_play and game_log:
        if current_time - last_update > 1.0 / replay_speed:
            current_index = (current_index + 1) % len(game_log)
            hex_map.load_from_json(game_log[current_index])
            last_update = current_time

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if not game_log:
                continue

            if event.key == pygame.K_RIGHT:
                # Следующее состояние
                current_index = min(current_index + 1, len(game_log) - 1)
                hex_map.load_from_json(game_log[current_index])

            elif event.key == pygame.K_LEFT:
                # Предыдущее состояние
                current_index = max(current_index - 1, 0)
                hex_map.load_from_json(game_log[current_index])

            elif event.key == pygame.K_HOME:
                # Первое состояние
                current_index = 0
                hex_map.load_from_json(game_log[current_index])

            elif event.key == pygame.K_END:
                # Последнее состояние
                current_index = len(game_log) - 1
                hex_map.load_from_json(game_log[current_index])

            elif event.key == pygame.K_SPACE:
                # Вкл/выкл автоматическое воспроизведение
                auto_play = not auto_play
                last_update = current_time

            elif event.key == pygame.K_UP:
                # Увеличить скорость воспроизведения
                replay_speed = min(replay_speed + 0.5, 10.0)

            elif event.key == pygame.K_DOWN:
                # Уменьшить скорость воспроизведения
                replay_speed = max(replay_speed - 0.5, 0.5)

            elif event.key == pygame.K_s:
                # Сохранить текущее состояние
                if hex_map:
                    test_data = generate_test_json()
                    save_game_state(test_data)
                    game_log = load_game_log()
                    current_index = len(game_log) - 1

    # Отрисовка
    screen.fill(BACKGROUND)
    if hex_map:
        hex_map.draw(screen, font)

        # Отображение информации о воспроизведении
        replay_text = [
            f"Состояние: {current_index + 1}/{len(game_log)}",
            f"Автовоспр.: {'ВКЛ' if auto_play else 'ВЫКЛ'} | Скорость: {replay_speed:.1f} шаг/сек",
            "Управление:",
            "  </>: предыдущее/следующее состояние",
            "  Home/End: первое/последнее состояние",
            "  Пробел: автовоспроизведение",
            "  ^/v: скорость воспроизведения",
            "  S: сохранить новое состояние"
        ]

        for i, text in enumerate(replay_text):
            text_surface = font.render(text, True, TEXT_COLOR)
            screen.blit(text_surface, (WIDTH - 400, 10 + i * 25))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
