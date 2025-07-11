import json
import os


def load_game_log(filename="game_log.json"):
    """Загружает все сохраненные игровые состояния из файла"""
    if not os.path.exists(filename):
        print(f"Файл {filename} не найден!")
        return []

    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Ошибка при загрузке файла: {e}")
        return []