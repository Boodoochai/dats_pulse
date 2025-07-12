import requests
import json
import logging
import os
import move_handler
import save_game_state
import time
import memory
import strategia_sobir
import strategia_razved
import strategia_voin

API_KEY = "7cb1df6c-f361-4c57-b833-bf2e96d95268"

pereriv_time = 5 * 60

reg_log = logging.getLogger('reg_loger')
arena_log = logging.getLogger('arena_loger')
log_log = logging.getLogger('log_loger')
moves_log = logging.getLogger('moves_loger')


class AntProtocolClient:
    def __init__(self, api_key: str, production: bool = False):
        self.api_key = api_key
        self.base_url = "https://games.datsteam.dev" if production else "https://games-test.datsteam.dev"
        self.session = requests.Session()
        self.session.headers.update({"X-Auth-Token": self.api_key, "Content-Type": "application/json"})

    def register(self):
        """Регистрация игрока."""
        url = f"{self.base_url}/api/register"
        resp = self.session.post(url)

        if resp.status_code != 200:
            print("Ошибка при регистрации")
            print(resp.content)
            return None
            # exit(1)

        # resp.raise_for_status()
        return resp.json()

    def get_arena(self):
        """Получить состояние арены: муравьи, враги, карта."""
        url = f"{self.base_url}/api/arena"
        resp = self.session.get(url)

        if resp.status_code != 200:
            print("Ошибка при запросе арены")
            print(resp.content)
            return None
            # exit(1)

        # resp.raise_for_status()
        return resp.json()

    def get_logs(self):
        """Получить логи игрока."""
        url = f"{self.base_url}/api/logs"
        resp = self.session.get(url)

        if resp.status_code != 200:
            print("Ошибка при запросе логов")
            print(resp.content)
            # exit(1)

        # resp.raise_for_status()
        return resp.json()

    def send_moves(self, moves: list):
        """
        Отправить ходы муравьёв.
        moves: список команд вида
        [
          {
            "ant": "uuid муравья",
            "path": [{"q": 1, "r": 2}, {"q": 1, "r": 3}]
          },
          ...
        ]
        """
        url = f"{self.base_url}/api/move"
        # payload = {"moves": moves}
        payload = {"moves": moves}
        resp = self.session.post(url, json=payload)

        if resp.status_code != 200:
            print("Ошибка при отпраке ходов")
            print(resp.content)
            return None
            # exit(1)

        # resp.raise_for_status()
        return resp.json()


def setup_logers(round_name: str):
    log_dir = round_name + '_logs'  # имя папки для логов

    # Создаем папку, если ее нет
    os.makedirs(log_dir, exist_ok=True)

    # Полные пути к файлам логов в этой папке
    reg_log_path = os.path.join(log_dir, 'reg.log')
    arena_log_path = os.path.join(log_dir, 'arena.log')
    log_log_path = os.path.join(log_dir, 'log.log')
    moves_log_path = os.path.join(log_dir, 'moves.log')

    reg_log.setLevel(logging.INFO)
    reg_handler = logging.FileHandler(reg_log_path)
    reg_handler.setFormatter(logging.Formatter('%(asctime)s - %(message)s'))
    reg_log.addHandler(reg_handler)

    arena_log.setLevel(logging.INFO)
    arena_handler = logging.FileHandler(arena_log_path)
    arena_handler.setFormatter(logging.Formatter('%(asctime)s - %(message)s'))
    arena_log.addHandler(arena_handler)

    log_log.setLevel(logging.INFO)
    log_handler = logging.FileHandler(log_log_path)
    log_handler.setFormatter(logging.Formatter('%(asctime)s - %(message)s'))
    log_log.addHandler(log_handler)

    moves_log.setLevel(logging.INFO)
    moves_handler = logging.FileHandler(moves_log_path)
    moves_handler.setFormatter(logging.Formatter('%(asctime)s - %(message)s'))
    moves_log.addHandler(moves_handler)


def start():
    client = AntProtocolClient(API_KEY, production=True)
    print('=' * 40)
    print("Регистрация...")
    reg_info = client.register()
    while (reg_info is None):
        time.sleep(1)
        reg_info = client.register()
        
        
    # print(json.dumps(reg_info, indent=2, ensure_ascii=False))
    st_time = time.time()
    cur_round = reg_info['realm']
    

    setup_logers(cur_round)

    reg_log.info(reg_info)

    if (reg_info['lobbyEndsIn'] > 0):
        pass

    en_time = time.time()
    d_time = en_time - st_time
    if d_time < reg_info['lobbyEndsIn']:
        print('игра начнётся через:', reg_info['lobbyEndsIn'] - d_time, 'секунд.')
        while (reg_info['lobbyEndsIn'] + 3 - d_time > 1):
            time.sleep(1)
            en_time = time.time()
            d_time = en_time - st_time
        else:
            if (reg_info['lobbyEndsIn'] + 3 - d_time > 0):
                time.sleep(reg_info['lobbyEndsIn'] + 3 - d_time)
    else:
        print('Игра началась', -reg_info['lobbyEndsIn'], 'секунд назад')

    mem = memory.Memory()
    last_move = -1
    cur_score = -1
    while True:
        print('-' * 40)
        print("Получение арены...")
        st_time = time.time()
        arena = client.get_arena()
        if (arena is None):
            st_time = time.time()
            en_time = time.time()
            d_time = en_time - st_time

            while (pereriv_time + 10 - d_time > 1):
                time.sleep(1)
                en_time = time.time()
                d_time = en_time - st_time
            else:
                time.sleep(pereriv_time + 10 - d_time + 0.1)
                return
        # print(json.dumps(arena, indent=2, ensure_ascii=False))
        print('Номер текущего раунда:', arena['turnNo'])
        if (last_move == -1):
            last_move = arena['turnNo']
        start_time = time.time()
        arena_log.info(arena)
        mem.update_from_arena(arena)
        en_time = time.time()
        d_time = en_time - st_time
        print('Обработка арены заняла:', d_time, 'секунд.')

        print()

        print()
        print("Получение логов...")
        st_time = time.time()
        logs = client.get_logs()
        if (logs is None):
            st_time = time.time()
            en_time = time.time()
            d_time = en_time - st_time

            while (pereriv_time + 10 - d_time > 1):
                time.sleep(1)
                en_time = time.time()
                d_time = en_time - st_time
            else:
                time.sleep(pereriv_time + 10 - d_time + 0.1)
                return
        log_log.info(logs)
        # print(json.dumps(logs, indent=2, ensure_ascii=False))
        en_time = time.time()
        d_time = en_time - st_time
        print('Запрос логов занял:', d_time, 'секунд.')
        
        st_time = time.time()
        
        if arena['turnNo'] - last_move >= 50:
            strategia_sobir.ACID_PENALTY = 10 ** 8
            strategia_voin.ACID_PENALTY = 10 ** 8
            strategia_razved.ACID_PENALTY = 10 ** 8
        else:
            strategia_sobir.ACID_PENALTY = -100
            strategia_voin.ACID_PENALTY = -100
            strategia_razved.ACID_PENALTY = -100
        if (arena['turnNo'] - last_move >= 55):
            last_move = arena['turnNo']
        
        moves = move_handler.do_moves(arena, logs, mem)
        en_time = time.time()
        d_time = en_time - st_time
        print('Обработка ходов заняла:', d_time, 'секунд.')
        
        moves_log.info(moves)
        mem = memory.Memory()
        print()
        print("Отправка ходов...")
        st_time = time.time()
        response = client.send_moves(moves)
        if (response is None):
            st_time == time.time()
            en_time = time.time()
            d_time = en_time - st_time

            while (pereriv_time + 10 - d_time > 1):
                time.sleep(1)
                en_time = time.time()
                d_time = en_time - st_time
            else:
                time.sleep(pereriv_time + 10 - d_time + 0.1)
                return
        # print(json.dumps(response, indent=2, ensure_ascii=False))
        en_time = time.time()
        d_time = en_time - st_time
        print('Отпрака ходов заняла:', d_time, 'секунд.')
        
        st_time = time.time()
        save_game_state.save_game_state(arena, cur_round[15:])
        # save_game_state.save_game_state(arena, cur_round[17:])
        en_time = time.time()
        d_time = en_time - st_time
        print('Сохранение карты заняло:', d_time, 'секунд.')

        print()
        end_time = time.time()
        round_duration = end_time - start_time
        print('На ход потрачено:', round_duration, 'секунд.')
        print('Осталось:', 300 - arena['turnNo'], 'раундов')
        # print('Осталось:', 300 - arena['turnNo'], 'раундов')
        print('Текущий счёт:', arena['score'])
        if (round_duration > arena['nextTurnIn']):
            continue
        else:
            print('До следующего хода жду', arena['nextTurnIn'] - round_duration + 0.01, 'секунд.')
            time.sleep(arena['nextTurnIn'] - round_duration + 0.01)

def main():
    while True:
        start()


# Пример использования:
if __name__ == "__main__":
    main()
