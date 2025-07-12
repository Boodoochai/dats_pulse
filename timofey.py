from load_game_state import load_game_log
from save_game_state import save_game_state, clear_game_log
from visual_deepseek_version import generate_test_json

if 0:
    clear_game_log()
else:
    save_game_state(generate_test_json(), "1")
    save_game_state(generate_test_json(), "1")
    save_game_state(generate_test_json(), "1")
    save_game_state(generate_test_json(), "1")
    save_game_state(generate_test_json(), "1")
    save_game_state(generate_test_json(), "1")

