from pathlib import Path

import cv2

from board_state import STILL_FRAMES, read_board, square_number, still_reading

PHOTOS = Path(__file__).parent / "photos"

# Every piece in this photo sits on the correct squares. Turned 180 degrees, it becomes the
# start position with the human's dark pieces at the bottom.
CORRECT_START = "20261118_183717.png"

# In this photo the board is set up turned 90 degrees, so the pieces sit on squares nobody plays on.
TURNED_BOARD = "20261118_183528.png"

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


def test_start_position():
    squares = read_board(cv2.rotate(photo(CORRECT_START), cv2.ROTATE_180))
    for number in range(1, 13):
        assert squares[number] == "human"
    for number in range(13, 21):
        assert squares[number] == "empty"
    for number in range(21, 33):
        assert squares[number] == "robot"


def test_turned_board_is_rejected():
    assert read_board(photo(TURNED_BOARD)) is None


def test_empty_board():
    assert set(read_board(photo(EMPTY_BOARD)).values()) == {"empty"}


def test_hand_on_edge_is_rejected():
    assert read_board(photo(HAND_ON_EDGE)) is None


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
