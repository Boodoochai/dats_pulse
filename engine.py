import requests
import json
import logging
import os
import move_handler
import save_game_state
import time

API_KEY = "7cb1df6c-f361-4c57-b833-bf2e96d95268"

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
            exit(1)
            
        resp.raise_for_status()
        return resp.json()

    def get_arena(self):
        """Получить состояние арены: муравьи, враги, карта."""
        url = f"{self.base_url}/api/arena"
        resp = self.session.get(url)
        
        if resp.status_code != 200:
            print("Ошибка при запросе арены")
            print(resp.content) 
            exit(1)
            
        resp.raise_for_status()
        return resp.json()

    def get_logs(self):
        """Получить логи игрока."""
        url = f"{self.base_url}/api/logs"
        resp = self.session.get(url)
        
        if resp.status_code != 200:
            print("Ошибка при запросе логов")
            print(resp.content) 
            exit(1)
            
        resp.raise_for_status()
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
        payload = {}
        resp = self.session.post(url, json=payload)
        
        if resp.status_code != 200:
            print("Ошибка при отпраке ходов")
            print(resp.content) 
            exit(1)
            

        resp.raise_for_status()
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
    client = AntProtocolClient(API_KEY, production=False)

    print("Регистрация...")
    reg_info = client.register()
    # print(json.dumps(reg_info, indent=2, ensure_ascii=False))
    
    cur_round = reg_info['realm']
    
    setup_logers(cur_round)
    
    reg_log.info(reg_info)

    if (reg_info['lobbyEndsIn'] > 0):
        pass

    while True:

        print("\nПолучение арены...")
        arena = client.get_arena()
        arena_log.info(arena)
        # print(json.dumps(arena, indent=2, ensure_ascii=False))

        start_time = time.time()

        save_game_state.save_game_state(arena, cur_round)

        print("\nПолучение логов...")
        logs = client.get_logs()
        log_log.info(logs)
        # print(json.dumps(logs, indent=2, ensure_ascii=False))
        
        moves = move_handler.do_moves(arena, logs)
        
        moves_log.info(moves)
        
        
        print("\nОтправка ходов...")
        response = client.send_moves(moves)
        # print(json.dumps(response, indent=2, ensure_ascii=False))
    
        end_time = time.time()
        round_duration = end_time - start_time
        if (round_duration > arena['nextTurnIn']):
            continue
        else:
            time.sleep(arena['nextTurnIn'] - round_duration + 0.01)
    
    
def main():
    start()

# Пример использования:
if __name__ == "__main__":
    main()
    
