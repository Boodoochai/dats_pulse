import os
import json
import time

# Папка для хранения логов раундов
LOG_DIR = "game_logs"

def ensure_log_dir():
    """Создает папку для логов, если она не существует"""
    if not os.path.exists(LOG_DIR):
        os.makedirs(LOG_DIR)

def get_round_filename(round_id):
    """Возвращает имя файла для указанного раунда"""
    return os.path.join(LOG_DIR, "round_" + round_id + ".json")


def save_game_state(state, round_id):
    """
    Сохраняет игровое состояние для указанного раунда.
    Создает новый файл или добавляет в существующий.
    """
    ensure_log_dir()
    filename = get_round_filename(round_id)

    # Проверяем существование файла
    if os.path.exists(filename):
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
        except:
            data = []
    else:
        data = []

    # Добавляем текущее состояние
    state_with_timestamp = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "state": state
    }
    data.append(state_with_timestamp)

    # Сохраняем обратно
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)

    print(f"Состояние сохранено в раунд {round_id}, файл: {filename}")


def clear_game_log(round_id):
    """Очищает лог указанного раунда"""
    ensure_log_dir()
    filename = get_round_filename(round_id)

    try:
        with open(filename, 'w') as f:
            json.dump([], f, indent=2)
        print(f"Лог раунда {round_id} очищен")
    except Exception as e:
        print(f"Ошибка очистки раунда {round_id}: {e}")