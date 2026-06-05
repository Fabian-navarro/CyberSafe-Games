# Manual Test Script for CyberSafe Games
# This script simulates some game logic without running the full Kivy app.

from utils import load_toml

def test_toml_loading():
    print("Testing TOML loading...")
    chat_data = load_toml('chat_game.toml')
    assert 'conversations' in chat_data
    print("Chat Game TOML loaded successfully.")
    
    conn_data = load_toml('connections_game.toml')
    assert 'categories' in conn_data
    print("Connections Game TOML loaded successfully.")
    
    sort_data = load_toml('sort_game.toml')
    assert 'sentences' in sort_data
    print("Sort Game TOML loaded successfully.")

if __name__ == "__main__":
    test_toml_loading()
    print("All basic logic tests passed!")
