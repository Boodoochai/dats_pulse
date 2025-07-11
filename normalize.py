def normalize_coordinates(game_state):
    """Нормализует координаты относительно поля 'spot'"""
    if 'spot' not in game_state:
        return game_state

    # Получаем координаты spot
    spot_q = game_state['spot']['q']
    spot_r = game_state['spot']['r']

    # Функция для нормализации координат
    def normalize(obj):
        if 'q' in obj and 'r' in obj:
            obj['q'] -= spot_q
            obj['r'] -= spot_r
        return obj

    # Нормализуем все объекты на карте
    game_state['map'] = [normalize(tile) for tile in game_state['map']]
    game_state['ants'] = [normalize(ant) for ant in game_state['ants']]
    game_state['enemies'] = [normalize(enemy) for enemy in game_state['enemies']]
    game_state['food'] = [normalize(food) for food in game_state['food']]

    # Нормализуем home
    game_state['home'] = [normalize(home) for home in game_state['home']]

    # Нормализуем сам spot
    game_state['spot'] = normalize(game_state['spot'])

    return game_state