"""Checks moves are read correctly from the photos, and illegal ones are rejected."""
from pathlib import Path

import cv2

from board_state import find_board_pieces, find_way, read_board, square_number
from moves import new_game, read_squares, whose_turn, find_move

PHOTOS = Path(__file__).parent.parent / "photos"

START_PHOTO = "20261118_183809.png"


def play(game, *moves):
    for text in moves:
        game.push([move for move in game.legal_moves() if move.pdn_move == text][0])


def where(number):
    """Row and column in the flattened picture of a square number."""
    for row in range(8):
        for col in range(8):
            if square_number(row, col) == number:
                return row, col


def test_camera_and_game_agree_on_the_start():
    photo = cv2.imread(str(PHOTOS / START_PHOTO))
    way = find_way(find_board_pieces(photo))
    assert read_board(photo, way) == read_squares(new_game())


def test_camera_numbers_match_the_game_library():
    """Every opening move the game library allows must be one diagonal step on the camera's grid.
    If the two numbered the squares differently, some of these would jump across the board."""
    for move in new_game().legal_moves():
        start, end = move.steps_move
        start_row, start_col = where(start)
        end_row, end_col = where(end)
        assert abs(start_row - end_row) == 1, move.pdn_move
        assert abs(start_col - end_col) == 1, move.pdn_move


def test_human_moves_first():
    assert whose_turn(new_game()) == "human"


def test_simple_move_is_found():
    game = new_game()
    seen = read_squares(game)
    seen[11] = "empty"
    seen[15] = "human"
    assert find_move(game, seen).pdn_move == "11-15"


def test_robot_move_is_found_on_its_turn():
    game = new_game()
    play(game, "11-15")
    seen = read_squares(game)
    seen[22] = "empty"
    seen[18] = "robot"
    assert find_move(game, seen).pdn_move == "22-18"


def test_capture_needs_the_captured_piece_removed():
    game = new_game()
    play(game, "11-15", "22-18")
    seen = read_squares(game)
    seen[15] = "empty"
    seen[22] = "human"
    assert find_move(game, seen) is None
    seen[18] = "empty"
    assert find_move(game, seen).pdn_move == "15x22"


def test_unchanged_board_is_not_a_move():
    game = new_game()
    assert find_move(game, read_squares(game)) is None


def test_illegal_move_is_rejected():
    game = new_game()
    seen = read_squares(game)
    seen[1] = "empty"
    seen[20] = "human"
    assert find_move(game, seen) is None


def test_moving_the_wrong_side_is_rejected():
    game = new_game()
    seen = read_squares(game)
    seen[22] = "empty"
    seen[18] = "robot"
    assert find_move(game, seen) is None
