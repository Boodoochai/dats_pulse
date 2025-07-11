import json
import os
import time


def save_game_state(state, filename="game_log.json"):
    """
    Сохраняет игровое состояние в файл JSON.
    Если файл существует, добавляет состояние в конец массива.
    """
    # Проверяем, существует ли файл
    if os.path.exists(filename):
        # Загружаем существующие данные
        with open(filename, 'r') as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                data = []
    else:
        data = []

    # Добавляем текущее состояние с временной меткой
    state_with_timestamp = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "state": state
    }
    data.append(state_with_timestamp)

    # Сохраняем обратно в файл
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)

    print(f"Состояние сохранено в {filename}, всего состояний: {len(data)}")

def clear_game_log(filename="game_log.json"):
    """Очищает файл лога, сохраняя его как пустой JSON-массив"""
    try:
        # Записываем пустой массив в файл
        with open(filename, 'w') as f:
            json.dump([], f, indent=2)
        print(f"Файл {filename} успешно очищен")
    except Exception as e:
        print(f"Ошибка при очистке файла: {e}")