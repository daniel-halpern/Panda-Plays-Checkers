"""Turns the pieces into checkers squares 1 to 32, and tells when the board is holding still.

The board can lie any way round under the camera. The start position shows which way,
and that is kept for the rest of the game.
"""
from board import find_corners, top_down
from pieces import find_pieces

# The human plays dark and the robot plays light.
# Squares are numbered 1 to 32 the standard checkers way, as the game library expects.
# Squares 1 to 4 are the human's back row, and 29 to 32 are the robot's back row.
OWNER = {"dark": "human", "light": "robot"}

START = {number: "human" if number <= 12 else "empty" if number <= 20 else "robot" for number in range(1, 33)}

# A reading counts as still once it has stayed the same for this many frames in a row.
# The camera gives 30 frames a second, so 15 is half a second.
STILL_FRAMES = 15


def square_number(row, col):
    """Standard checkers number of a square, on a board seen from the human's side.
    Row 7 is the human's back row. Gives None for the squares nobody plays on."""
    near_row = 7 - row
    near_col = 7 - col
    if (near_row + near_col) % 2 == 0:
        return None
    return near_row * 4 + near_col // 2 + 1


def turn_square(row, col, way):
    """Where a square ends up when the board is seen one of 8 ways.
    Ways 0 to 3 turn the board that many quarter turns, and ways 4 to 7 also mirror it.
    The board can be set down any way round, and people sometimes play on the light squares,
    so one of these 8 ways always shows it as a correctly set up board seen from the human's side."""
    for _ in range(way % 4):
        row, col = 7 - col, row
    if way >= 4:
        col = 7 - col
    return row, col


def find_board_pieces(image):
    """The pieces in a camera picture, or None if the board isn't found."""
    corners = find_corners(image)
    if corners is None:
        return None
    return find_pieces(top_down(image, corners))


def label_squares(pieces, way):
    """Every playable square labelled "empty", "human" or "robot", in the same format the game logic uses.
    Gives None if a piece sits somewhere no piece can be, like halfway through a move."""
    squares = {number: "empty" for number in range(1, 33)}
    for piece in pieces:
        number = square_number(*turn_square(piece["row"], piece["col"], way))
        if number is None:
            return None
        squares[number] = OWNER[piece["colour"]]
    return squares


def find_way(pieces):
    """Which of the 8 ways makes these pieces read as the start position, or None if none does."""
    for way in range(8):
        if label_squares(pieces, way) == START:
            return way
    return None


def read_board(image, way):
    """The labelled squares of a camera picture, with the board seen the given way.
    Gives None if the board isn't found or a piece sits somewhere no piece can be."""
    pieces = find_board_pieces(image)
    if pieces is None:
        return None
    return label_squares(pieces, way)


def still_reading(readings):
    """The reading, once the last STILL_FRAMES readings are all the same and all found.
    Gives None while a hand is moving pieces or the board isn't found."""
    if len(readings) < STILL_FRAMES:
        return None
    last = readings[-STILL_FRAMES:]
    if last[0] is None:
        return None
    for reading in last:
        if reading != last[0]:
            return None
    return last[0]
