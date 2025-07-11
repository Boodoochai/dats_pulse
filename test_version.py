import requests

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
        resp.raise_for_status()
        return resp.json()

    def get_arena(self):
        """Получить состояние арены: муравьи, враги, карта."""
        url = f"{self.base_url}/api/arena"
        resp = self.session.get(url)
        resp.raise_for_status()
        return resp.json()

    def get_logs(self):
        """Получить логи игрока."""
        url = f"{self.base_url}/api/logs"
        resp = self.session.get(url)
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
        payload = {}
        resp = self.session.post(url, json=payload)
        print(resp.content)
        resp.raise_for_status()
        return resp.json()

# Пример использования:
if __name__ == "__main__":
    import json

    API_KEY = "7cb1df6c-f361-4c57-b833-bf2e96d95268"

    client = AntProtocolClient(API_KEY, production=False)

    print("Регистрация...")
    reg_info = client.register()
    print(json.dumps(reg_info, indent=2, ensure_ascii=False))

    print("\nПолучение арены...")
    arena = client.get_arena()
    print(json.dumps(arena, indent=2, ensure_ascii=False))

    print("\nПолучение логов...")
    logs = client.get_logs()
    print(json.dumps(logs, indent=2, ensure_ascii=False))

    if (reg_info['lobbyEndsIn'] <= 0):
        # Пример отправки ходов (пустой список - без ходов)
        print("\nОтправка ходов...")
        response = client.send_moves([])
        print(json.dumps(response, indent=2, ensure_ascii=False))
    
