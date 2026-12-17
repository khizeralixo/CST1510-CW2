# I wrote 10 pytest checks to test login, SQLite CRUD, SQL Injection blocking, my Game classes, and the AI helper.

import pandas as pd

from app_model.ai import ask_ai, build_data_summary
from app_model.db import connect_database
from app_model.game import Game, GameStats
from app_model.records import add_record, count_records, delete_record, get_all_records, search_records, update_record
from app_model.schema import create_user_table
from app_model.users import get_user, login_user, register_user

# I create a temporary test database for each test so my real Data/app.db is never touched

def make_db(tmp_path):
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)
    return conn

def make_games_db(tmp_path):
    conn = make_db(tmp_path)
    df = pd.DataFrame({
        "Rank": [1, 2],
        "Name": ["Mario Kart", "Tetris"],
        "Platform": ["Wii", "GB"],
        "Year": [2008, 1989],
        "Genre": ["Racing", "Puzzle"],
        "Publisher": ["Nintendo", "Nintendo"],
        "NA_Sales": [15.8, 23.2],
        "EU_Sales": [12.8, 2.2],
        "JP_Sales": [3.7, 4.2],
        "Other_Sales": [3.3, 0.5],
        "Global_Sales": [35.8, 30.2],
    })
    df.to_sql("records", conn, index=False)
    return conn

# I test here that if a new user can register and then log in with the same password

def test_register_and_login(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "player1", "secret123")[0] is True
    assert login_user(conn, "player1", "secret123")[0] is True

# I make sure that the login fails when someone types the wrong password

def test_wrong_password_rejected(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "player1", "secret123")
    assert login_user(conn, "player1", "wrongpass")[0] is False

# I check that two users cannot register with the same username even with capital letters

def test_duplicate_username_rejected(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "player1", "secret123")
    assert register_user(conn, "PLAYER1", "Secret123")[0] is False

# I check that the database saves a hashed password and not the real text

def test_password_is_hashed(tmp_path):
    conn = make_db(tmp_path)
    register_user(conn, "player1", "secret123")
    stored_hash = get_user(conn, "player1")[2]
    assert "secret123" not in stored_hash

# I test adding a game, changing its sales, and deleting it from the database

def test_add_update_delete_game(tmp_path):
    conn = make_games_db(tmp_path)
    game = Game("Zelda", "Switch", 2017, "Action", "Nintendo", 29.0)
    add_record(conn, game.to_dict())
    assert count_records(conn) == 3
    assert update_record(conn, 1, "Global_Sales", 40.0) == 1
    assert get_all_records(conn).iloc[0]["Global_Sales"] == 40.0
    assert delete_record(conn, 1) == 1
    assert count_records(conn) == 2

# I check that searching for Mario finds the matching game row

def test_search_game_by_name(tmp_path):
    conn = make_games_db(tmp_path)
    results = search_records(conn, "Name", "Mario")
    assert len(results) == 1

# I test that putting SQL code into a column name gets blocked with an error

def test_unknown_column_blocks_sql_injection(tmp_path):
    conn = make_games_db(tmp_path)
    try:
        search_records(conn, "Name; DROP TABLE records", "Mario")
        assert False, "Expected ValueError"
    except ValueError:
        pass

# I check that my is_hit method returns True only for games with 1M+ sales

def test_game_is_hit_method():
    hit_game = Game("Halo", "Xbox", 2001, "Shooter", "Microsoft", 5.0)
    indie_game = Game("Tiny Game", "PC", 2020, "Indie", "Self", 0.2)
    assert hit_game.is_hit() is True
    assert indie_game.is_hit() is False

# I test that my Gamestats class counts games and finds the top game

def test_game_stats_summary(tmp_path):
    conn = make_games_db(tmp_path)
    stats = GameStats(get_all_records(conn))
    assert stats.total_games() == 2
    assert stats.top_game_name() == "Mario Kart"
    assert stats.hit_count() == 2

#I made a fake AI client so that i can test the asi_ai feature that i added without internet or a real key

class FakeClient:
    def __init__(self):
        self.sent = None
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        self.sent = kwargs["messages"]
        message = type("Message", (), {"content": "fake answer"})()
        choice = type("Choice", (), {"message": message})()
        return type("Response", (), {"choices": [choice]})()

# i check that ask_ai sends my question and gives back the reply

def test_ask_ai_uses_fake_client():
    client = FakeClient()
    answer = ask_ai("How many games?", pd.DataFrame({"Name": ["Mario"]}), client = client)
    assert answer == "fake answer"
    assert client.sent[-1] == {"role": "user", "content": "How many games?"}
