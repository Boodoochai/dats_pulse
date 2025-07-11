import json
import os

from dats_pulse.save_game_state import get_round_filename, ensure_log_dir, LOG_DIR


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
    """Возвращает список доступных раундов"""
    ensure_log_dir()
    rounds = []

    for filename in os.listdir(LOG_DIR):
        if filename.startswith("round_") and filename.endswith(".json"):
            try:
                round_id = int(filename[6:-5])
                rounds.append(round_id)
            except:
                continue

    return sorted(rounds)