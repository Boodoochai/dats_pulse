def normalize_coordinates(game_state):
    """Нормализует координаты относительно поля 'spot'"""
    if 'state' not in game_state or 'spot' not in game_state['state']:
        print(game_state)
        return game_state

    # Получаем координаты spot
    spot_q = game_state['state']['spot']['q']
    spot_r = game_state['state']['spot']['r']

    # Функция для нормализации координат
    def normalize(obj):
        if 'q' in obj and 'r' in obj:
            obj['q'] -= spot_q
            obj['r'] -= spot_r
        return obj

    # Нормализуем все объекты на карте
    game_state['state']['map'] = [normalize(tile) for tile in game_state['state']['map']]
    game_state['state']['ants'] = [normalize(ant) for ant in game_state['state']['ants']]
    game_state['state']['enemies'] = [normalize(enemy) for enemy in game_state['state']['enemies']]
    game_state['state']['food'] = [normalize(food) for food in game_state['state']['food']]

    # Нормализуем home
    game_state['state']['home'] = [normalize(home) for home in game_state['state']['home']]

    # Нормализуем сам spot
    game_state['state']['spot'] = normalize(game_state['state']['spot'])

    if "moves" in game_state['state']:
        for i in game_state['state']['moves']:
            for j in i['path']:
                j['q'] -= spot_q
                j['r'] -= spot_r


    return game_state