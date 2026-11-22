"""Checks the right pieces are found in the saved photos, on the right squares."""
from pathlib import Path

import cv2
import numpy as np
import pytest

from board import CELL, SIZE, find_corners, top_down
from pieces import find_pieces

PHOTOS = Path(__file__).parent.parent / "photos"
EMPTY_BOARDS = ["20261118_183154.png", "20261118_183402.png", "20261118_183413.png"]
FULL_BOARDS = ["20261118_183528.png", "20261118_183542.png", "20261118_183556.png", "20261118_183653.png",
               "20261118_183717.png", "20261118_183747.png", "20261118_183809.png", "20261118_183859.png",
               "20261118_183908.png", "20261118_184306.png"]


def pieces_in(name):
    image = cv2.imread(str(PHOTOS / name))
    return find_pieces(top_down(image, find_corners(image)))


def test_empty_boards_have_no_pieces():
    for name in EMPTY_BOARDS:
        assert pieces_in(name) == [], name


def test_full_boards_have_twelve_of_each():
    for name in FULL_BOARDS:
        colours = [piece["colour"] for piece in pieces_in(name)]
        assert colours.count("dark") == 12, name
        assert colours.count("light") == 12, name


def test_start_position_rows():
    for piece in pieces_in("20261118_183528.png"):
        if piece["colour"] == "dark":
            assert piece["row"] <= 2
        else:
            assert piece["row"] >= 5


def test_no_two_pieces_share_a_square():
    for photo in sorted(PHOTOS.glob("*.png")):
        image = cv2.imread(str(photo))
        corners = find_corners(image)
        if corners is not None:
            squares = [(p["row"], p["col"]) for p in find_pieces(top_down(image, corners))]
            assert len(squares) == len(set(squares)), photo.name


def test_offset_of_a_drawn_piece():
    """Draw one dark piece 10 pixels right of and 6 pixels above the centre of row 3, column 4.
    Some noise is added because a perfectly smooth drawing gets too few votes from HoughCircles.
    Real photos always have this noise from the wood grain and the camera."""
    flat = np.full((SIZE, SIZE, 3), 150, np.uint8)
    centre_x = round(4.5 * CELL) + 10
    centre_y = round(3.5 * CELL) - 6
    cv2.circle(flat, (centre_x, centre_y), 28, (30, 30, 30), -1)
    noise = np.random.default_rng(0).integers(0, 30, flat.shape, dtype=np.uint8)
    flat = cv2.add(flat, noise)
    pieces = find_pieces(flat)
    assert len(pieces) == 1
    assert pieces[0]["row"] == 3
    assert pieces[0]["col"] == 4
    assert pieces[0]["colour"] == "dark"
    assert pieces[0]["offset_mm"] == pytest.approx((5.0, -3.0), abs=1)
