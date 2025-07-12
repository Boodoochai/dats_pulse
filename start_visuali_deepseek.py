import time

import pygame

from load_game_state import load_game_log, list_available_rounds
from save_game_state import save_game_state, clear_game_log
from visual_deepseek_version import WIDTH, HEIGHT, HexMap, generate_test_json, BACKGROUND, TEXT_COLOR


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("AntProtocol Visualizer - Round Manager")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont(None, 24)

    # Начальные значения
    current_round = 1
    game_log = []
    current_index = 0
    hex_map = None
    auto_play = False
    replay_speed = 1.0
    last_update = time.time()

    # UI элементы
    input_active = False
    input_text = ""
    input_prompt = ""
    input_callback = None
    # Таймер для анимации
    animation_timer = 0
    animation_speed = 0.5  # Скорость анимации (сегментов в секунду)

    def handle_round_input(text):
        nonlocal current_round, game_log, hex_map, current_index
        # Просто используем текст как есть
        game_log = load_game_log(text)
        if game_log:
            current_round = text
            current_index = len(game_log) - 1
            hex_map = HexMap(game_log[current_index])
            return True
        return False

    def handle_save_input(text):
        nonlocal current_round
        try:
            test_data = generate_test_json()
            save_game_state(test_data, text)
            current_round = text  # Обновляем текущий раунд
            return True
        except Exception as e:
            print(f"Ошибка сохранения: {e}")
            return False

    def handle_clear_input(text):
        try:
            clear_game_log(text)
            return True
        except Exception as e:
            print(f"Ошибка очистки: {e}")
            return False

    running = True
    while running:
        current_time = time.time()
        delta_time = clock.get_time() / 1000.0  # В секундах
        current_time = time.time()



        # Автоматическое воспроизведение
        if auto_play and game_log:
            if current_time - last_update > 1.0 / replay_speed:
                current_index = (current_index + 1) % len(game_log)
                if hex_map:
                    hex_map.load_from_json(game_log[current_index])
                last_update = current_time

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if input_active:
                    if event.key == pygame.K_RETURN:
                        # Завершение ввода
                        input_active = False
                        if input_callback and input_callback(input_text):
                            pass  # Успешная обработка

                    elif event.key == pygame.K_BACKSPACE:
                        input_text = input_text[:-1]

                    elif event.key == pygame.K_ESCAPE:
                        input_active = False

                    else:
                        # Добавление символа
                        input_text += event.unicode

                else:
                    # Основные команды
                    if event.key == pygame.K_l:  # Load round
                        input_active = True
                        input_text = str(current_round)
                        input_prompt = "Load round:"
                        input_callback = handle_round_input

                    elif event.key == pygame.K_s:  # Save to round
                        input_active = True
                        input_text = str(current_round)
                        input_prompt = "Save to round:"
                        input_callback = handle_save_input

                    elif event.key == pygame.K_c:  # Clear round
                        input_active = True
                        input_text = str(current_round)
                        input_prompt = "Clear round:"
                        input_callback = handle_clear_input

                    elif event.key == pygame.K_RIGHT and game_log:
                        # Следующее состояние
                        current_index = min(current_index + 1, len(game_log) - 1)
                        if hex_map:
                            hex_map.load_from_json(game_log[current_index])

                    elif event.key == pygame.K_LEFT and game_log:
                        # Предыдущее состояние
                        current_index = max(current_index - 1, 0)
                        if hex_map:
                            hex_map.load_from_json(game_log[current_index])

                    elif event.key == pygame.K_HOME and game_log:
                        # Первое состояние
                        current_index = 0
                        if hex_map:
                            hex_map.load_from_json(game_log[current_index])

                    elif event.key == pygame.K_END and game_log:
                        # Последнее состояние
                        current_index = len(game_log) - 1
                        if hex_map:
                            hex_map.load_from_json(game_log[current_index])

                    elif event.key == pygame.K_SPACE and game_log:
                        # Вкл/выкл автоматическое воспроизведение
                        auto_play = not auto_play
                        last_update = current_time

                    elif event.key == pygame.K_UP:
                        # Увеличить скорость воспроизведения
                        replay_speed = min(replay_speed + 0.5, 10.0)

                    elif event.key == pygame.K_DOWN:
                        # Уменьшить скорость воспроизведения
                        replay_speed = max(replay_speed - 0.5, 0.5)
            # Добавляем управление анимацией
            if event.type == pygame.KEYDOWN and not input_active:
                if event.key == pygame.K_a:
                    # Вкл/выкл анимацию
                    animation_speed = 0 if animation_speed > 0 else 0.5
                elif event.key == pygame.K_PLUS or event.key == pygame.K_EQUALS:
                    # Увеличить скорость анимации
                    animation_speed = min(animation_speed + 0.1, 2.0)
                elif event.key == pygame.K_MINUS:
                    # Уменьшить скорость анимации
                    animation_speed = max(animation_speed - 0.1, 0.1)
        # Отрисовка
        screen.fill(BACKGROUND)

        # Автоматическое воспроизведение
        if auto_play and game_log:
            if current_time - last_update > 1.0 / replay_speed:
                current_index = (current_index + 1) % len(game_log)
                if hex_map:
                    hex_map.load_from_json(game_log[current_index])
                last_update = current_time

        # Обновление анимации
        if hex_map:
            animation_timer += delta_time
            if animation_timer > 0.05:  # Обновляем анимацию каждые 50мс
                hex_map.update_animation(animation_timer * animation_speed)
                animation_timer = 0

        # Рисуем игровое состояние
        if hex_map:
            hex_map.draw(screen, font)
        else:
            # Отображение сообщения при отсутствии данных
            text = font.render("No game data loaded. Press S to save random test state.", True, TEXT_COLOR)
            screen.blit(text, (WIDTH // 2 - 200, HEIGHT // 2))

        # Отображение информации
        info_y = 10
        info_lines = [
            f"Текущий раунд: {current_round}",
            f"Состояний: {len(game_log)} | Позиция: {current_index + 1}/{len(game_log) if game_log else 0}",
            f"Автовоспр.: {'ВКЛ' if auto_play else 'ВЫКЛ'} | Скорость: {replay_speed:.1f}",
            "Управление:",
            "  L: загрузить раунд",
            "  S: сохранить состояние в раунд",
            "  C: очистить раунд",
            "  </>: предыдущее/следующее состояние",
            "  Home/End: первое/последнее состояние",
            "  Пробел: автовоспроизведение",
            "  ^/v: скорость воспроизведения",
            f"Анимация: {'ВКЛ' if animation_speed > 0 else 'ВЫКЛ'} | Скорость: {animation_speed:.1f}",
            "Управление анимацией:",
            "  A: вкл/выкл анимацию",
            "  +/-: скорость анимации"
        ]

        # Список доступных раундов
        available_rounds = list_available_rounds()

        # Изменение здесь: разбиваем информацию на два столбца
        # Левый столбец - основная информация
        left_column = info_lines
        left_width = max(font.size(line)[0] for line in info_lines) if info_lines else 0

        # Правый столбец - доступные раунды
        right_column = []
        if available_rounds:
            # Разбиваем список раундов на строки по 10 раундов
            chunks = [available_rounds[i:i + 10] for i in range(0, len(available_rounds), 10)]
            right_column = [f"Доступные раунды:"] + [", ".join(map(str, chunk)) for chunk in chunks]

        # Отображаем левый столбец
        for i, line in enumerate(left_column):
            text_surface = font.render(line, True, TEXT_COLOR)
            screen.blit(text_surface, (10, 10 + i * 25))

        # Отображаем правый столбец
        for i, line in enumerate(right_column):
            text_surface = font.render(line, True, TEXT_COLOR)
            # Позиционируем справа с отступом
            screen.blit(text_surface, (WIDTH - 400, 10 + i * 25))

        # Отображение ввода
        if input_active:
            pygame.draw.rect(screen, (50, 50, 70), (WIDTH // 2 - 200, HEIGHT // 2 - 25, 400, 50))
            pygame.draw.rect(screen, (100, 100, 150), (WIDTH // 2 - 200, HEIGHT // 2 - 25, 400, 50), 2)

            prompt = font.render(input_prompt, True, (200, 200, 255))
            screen.blit(prompt, (WIDTH // 2 - 190, HEIGHT // 2 - 20))

            input_display = font.render(input_text, True, (255, 255, 255))
            screen.blit(input_display, (WIDTH // 2 - 190, HEIGHT // 2 + 5))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()