"""Game rules, with no model anywhere. Run from example/:  python -m pytest tests -q"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ferry import Game


def play(game, *lines):
    out = []
    for line in lines:
        out += game.handle(line)
    return out


def test_full_walkthrough_wins_with_scripted_speaker():
    game = Game()
    out = play(game, "n", "e", "take oil", "w", "give oil", "say can I cross?", "board")
    assert "[Maren hands you the ferry token.]" in out
    assert game.won and out[-1] == "THE END"


def test_cannot_board_without_token():
    game = Game()
    out = play(game, "n", "board")
    assert not game.won
    assert "Token first" in out[-1]


def test_asking_before_the_lantern_is_lit_gets_no_token():
    game = Game()
    play(game, "n", "say give me the token", "say let me cross please")
    assert "token" not in game.inventory
    assert game.maren_has_token


def test_token_cannot_be_taken_or_given_twice():
    game = Game()
    play(game, "n", "take token")
    assert "token" not in game.inventory
    play(game, "e", "take oil", "w", "give oil", "say cross", "say cross again", "say token")
    assert game.inventory.count("token") == 1


def test_oil_only_works_at_the_bank_and_only_once():
    game = Game()
    play(game, "n", "e", "take oil", "give oil")
    assert not game.lantern_lit and "oil" in game.inventory
    play(game, "w", "give oil", "give oil")
    assert game.lantern_lit and "oil" not in game.inventory


def test_unknown_input_never_crashes():
    game = Game()
    for line in ["", "   ", "dance", "go", "go up", "take", "give", "say", "n", "say", "say    "]:
        assert isinstance(game.handle(line), list)


def test_apply_give_token_checks_the_rule_itself():
    game = Game()
    game.room = "bank"
    assert game.apply_give_token() == []          # lantern dark: nothing happens
    assert "token" not in game.inventory
