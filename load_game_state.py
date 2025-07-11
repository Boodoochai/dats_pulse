import json
import os

from save_game_state import get_round_filename, ensure_log_dir, LOG_DIR


def load_game_log(round_id):
    """Загружает лог для указанного раунда"""
    ensure_log_dir()
    filename = get_round_filename(round_id)

    if not os.path.exists(filename):
        print(f"Файл раунда {round_id} не найден!")
        return []

    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Ошибка загрузки раунда {round_id}: {e}")
        return []


def list_available_rounds():
    """Возвращает список доступных раундов (как они сохранены)"""
    ensure_log_dir()
    rounds = []

    for filename in os.listdir(LOG_DIR):
        if filename.endswith(".json"):
            # Извлекаем оригинальное имя раунда из имени файла
            round_name = filename[:-5]  # Убираем .json
            rounds.append(round_name)

    return sorted(rounds)