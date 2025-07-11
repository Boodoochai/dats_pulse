import requests
import time
import random

# === НАСТРОЙКИ ===
API_BASE_URL = "https://games.datsteam.dev/api"  # Поменяй на финальный URL при необходимости
TEAM_TOKEN = "ваш_токен_от_капитана"

HEADERS = {
    "Authorization": f"Bearer {TEAM_TOKEN}",
    "Content-Type": "application/json"
}

# === API: получение информации о себе ===
def get_me():
    response = requests.get(f"{API_BASE_URL}/v1/team/me", headers=HEADERS)
    response.raise_for_status()
    return response.json()

# === API: регистрация на раунд ===
def register_for_round(round_id: str):
    response = requests.post(f"{API_BASE_URL}/v1/round/{round_id}/register", headers=HEADERS)
    if response.status_code == 409:
        print("Уже зарегистрированы на раунд")
    else:
        response.raise_for_status()
    print("✅ Зарегистрирован на раунд", round_id)

# === API: получить информацию о текущем раунде ===
def get_current_round():
    response = requests.get(f"{API_BASE_URL}/v1/round/current", headers=HEADERS)
    response.raise_for_status()
    return response.json()

# === API: получить состояние карты и юнитов ===
def get_game_state(round_id: str):
    response = requests.get(f"{API_BASE_URL}/v1/round/{round_id}/state", headers=HEADERS)
    response.raise_for_status()
    return response.json()

# === API: отдать команды юнитам ===
def post_orders(round_id: str, orders: list):
    payload = {"orders": orders}
    response = requests.post(f"{API_BASE_URL}/v1/round/{round_id}/order", headers=HEADERS, json=payload)
    response.raise_for_status()
    print("✅ Команды отправлены")


# === Простая стратегия-заглушка ===
def run_bot():
    me = get_me()
    print("👑 Команда:", me["name"])

    round_info = get_current_round()
    round_id = round_info["id"]
    print("🎯 Текущий раунд:", round_id)

    register_for_round(round_id)

    while True:
        try:
            state = get_game_state(round_id)
            units = state.get("ants", [])
            my_units = [u for u in units if u["teamId"] == me["id"]]

            orders = []

            for unit in my_units:
                # Заглушка: двигаемся случайно на 1 гекс рядом
                q, r = unit["position"]["q"], unit["position"]["r"]
                directions = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1)]
                dq, dr = random.choice(directions)
                target = {"q": q + dq, "r": r + dr}
                orders.append({
                    "unitId": unit["id"],
                    "path": [target]
                })

            if orders:
                post_orders(round_id, orders)
            else:
                print("🛌 Нет юнитов для действий")

            time.sleep(2)  # соответствие длине хода

        except requests.HTTPError as e:
            print("❌ Ошибка запроса:", e)
            break
        except KeyboardInterrupt:
            print("⏹ Остановлено вручную")
            break


if __name__ == "__main__":
    run_bot()
