"""Checks the square numbers, finding the start position any way round, and the holding still check."""
from pathlib import Path

import cv2

from board_state import (START, STILL_FRAMES, find_board_pieces, find_way, read_board, square_number,
                         still_reading, turn_square)

PHOTOS = Path(__file__).parent.parent / "photos"

# Start positions set down different ways round, including one played on the light squares.
DARK_AT_TOP = "20261118_183528.png"
DARK_AT_BOTTOM = "20261118_183809.png"
ON_LIGHT_SQUARES = "20261118_183717.png"

# One side is on the dark squares and the other on the light squares, so it can't be a real start.
MIXED_SQUARES = "20261118_183653.png"

# Pieces have already moved.
MID_GAME = "20261118_184549.png"

EMPTY_BOARD = "20261118_183154.png"
HAND_ON_EDGE = "20261118_183746.png"


def photo(name):
    return cv2.imread(str(PHOTOS / name))


def test_square_numbers():
    assert square_number(7, 6) == 1
    assert square_number(7, 0) == 4
    assert square_number(0, 7) == 29
    assert square_number(0, 1) == 32
    assert square_number(7, 7) is None


def test_every_square_gets_one_number():
    numbers = [square_number(row, col) for row in range(8) for col in range(8)]
    playable = [number for number in numbers if number is not None]
    assert sorted(playable) == list(range(1, 33))


def test_each_way_moves_every_square_somewhere_different():
    for way in range(8):
        moved = {turn_square(row, col, way) for row in range(8) for col in range(8)}
        assert len(moved) == 64


def test_start_found_whichever_way_round():
    for name in [DARK_AT_TOP, DARK_AT_BOTTOM, ON_LIGHT_SQUARES]:
        image = photo(name)
        way = find_way(find_board_pieces(image))
        assert way is not None, name
        assert read_board(image, way) == START, name


def test_start_found_when_the_camera_is_turned():
    for turn in [cv2.ROTATE_90_CLOCKWISE, cv2.ROTATE_180, cv2.ROTATE_90_COUNTERCLOCKWISE]:
        assert find_way(find_board_pieces(cv2.rotate(photo(DARK_AT_BOTTOM), turn))) is not None


def test_not_a_start_position():
    for name in [MIXED_SQUARES, MID_GAME, EMPTY_BOARD]:
        assert find_way(find_board_pieces(photo(name))) is None, name


def test_empty_board():
    for way in range(8):
        assert set(read_board(photo(EMPTY_BOARD), way).values()) == {"empty"}


def test_hand_on_edge_is_rejected():
    assert read_board(photo(HAND_ON_EDGE), 0) is None


def test_still_after_enough_frames():
    reading = {1: "human", 2: "empty"}
    assert still_reading([reading] * (STILL_FRAMES - 1)) is None
    assert still_reading([reading] * STILL_FRAMES) == reading


def test_not_still_while_changing():
    before = {1: "human", 2: "empty"}
    after = {1: "empty", 2: "human"}
    assert still_reading([before] * STILL_FRAMES + [after]) is None
    assert still_reading([before] * STILL_FRAMES + [after] * STILL_FRAMES) == after


def test_not_still_without_a_board():
    assert still_reading([None] * STILL_FRAMES) is None


def test_way_zero_counts_as_still():
    """Way 0 is a real answer, not a missing one."""
    assert still_reading([0] * STILL_FRAMES) == 0
