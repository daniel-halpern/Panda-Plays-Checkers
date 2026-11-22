"""Checks the board is found in the saved photos, and rejected when a hand covers its edge."""
from pathlib import Path

import cv2
import numpy as np

from board import CELL, find_corners, top_down

PHOTOS = Path(__file__).parent.parent / "photos"
EMPTY_BOARDS = ["20261118_183154.png", "20261118_183402.png", "20261118_183413.png"]
HAND_ON_EDGE = ["20261118_183525.png", "20261118_183746.png", "20261118_184932.png"]


def brightness(flat, row, col):
    margin = CELL // 4
    patch = flat[row * CELL + margin:(row + 1) * CELL - margin,
                 col * CELL + margin:(col + 1) * CELL - margin]
    return cv2.cvtColor(patch, cv2.COLOR_BGR2GRAY).mean()


def test_board_found_without_hands():
    for photo in sorted(PHOTOS.glob("*.png")):
        if photo.name not in HAND_ON_EDGE:
            assert find_corners(cv2.imread(str(photo))) is not None, photo.name


def test_hand_on_edge_is_rejected():
    for name in HAND_ON_EDGE:
        assert find_corners(cv2.imread(str(PHOTOS / name))) is None, name


def test_black_picture_has_no_board():
    """A webcam's first few frames can be black while it adjusts."""
    assert find_corners(np.zeros((720, 1280, 3), np.uint8)) is None


def test_grid_lines_up_with_squares():
    """On an empty board every square should be darker or lighter than its neighbour,
    which only happens if the grid sits right on the squares."""
    for name in EMPTY_BOARDS:
        image = cv2.imread(str(PHOTOS / name))
        flat = top_down(image, find_corners(image))
        for row in range(8):
            for col in range(7):
                left = brightness(flat, row, col)
                right = brightness(flat, row, col + 1)
                assert abs(left - right) > 30, (name, row, col)


def test_corners_match_photo():
    image = cv2.imread(str(PHOTOS / "20261118_183154.png"))
    expected = np.float32([[416, 62], [1061, 53], [1057, 695], [422, 693]])
    assert np.abs(find_corners(image) - expected).max() < 5
