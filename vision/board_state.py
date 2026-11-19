from board import find_corners, top_down
from pieces import find_pieces

# The human plays dark and sits at the bottom of the camera picture. The robot plays light, at the top.
# Squares are numbered 1 to 32 the standard checkers way, as the game library expects.
# Squares 1 to 4 are the human's back row, and 29 to 32 are the robot's back row.
OWNER = {"dark": "human", "light": "robot"}

# A reading counts as still once it has stayed the same for this many frames in a row.
# The camera gives 30 frames a second, so 15 is half a second.
STILL_FRAMES = 15


def square_number(row, col):
    """Standard checkers number of a square, from its row and column in the flattened picture.
    Gives None for the squares nobody plays on.
    On a correctly set up board, each player has a playable dark square in their near left corner."""
    near_row = 7 - row
    near_col = 7 - col
    if (near_row + near_col) % 2 == 0:
        return None
    return near_row * 4 + near_col // 2 + 1


def read_board(image):
    """Every playable square labelled "empty", "human" or "robot", in the same format the game logic uses.
    Gives None if the board isn't found or a piece sits somewhere no piece can be, like halfway through a move."""
    corners = find_corners(image)
    if corners is None:
        return None
    squares = {number: "empty" for number in range(1, 33)}
    for piece in find_pieces(top_down(image, corners)):
        number = square_number(piece["row"], piece["col"])
        if number is None:
            return None
        squares[number] = OWNER[piece["colour"]]
    return squares


def still_reading(readings):
    """The board reading, once the last STILL_FRAMES readings are all the same and all found.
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
