"""The checkers rules, from the pydraughts library.

Compares what the camera sees with the game so far, and works out which legal move was made.
"""
from draughts import AmericanBoard, Color

# The game library calls the two sides black and white. Black moves first.
# The human plays the dark pieces, so the human is black, on squares 1 to 12 at the start.
HUMAN = Color.BLACK
ROBOT = Color.WHITE


def new_game():
    return AmericanBoard()


def read_squares(game):
    """Every square labelled "empty", "human" or "robot", in the same format as board_state.read_board.
    Kings get the same label as ordinary pieces, because the camera can't tell them apart from above."""
    squares = {number: "empty" for number in range(1, 33)}
    _, white_part, black_part = game.fen.split(":")
    for part, owner in [(white_part, "robot"), (black_part, "human")]:
        for piece in part[1:].split(","):
            if piece:
                squares[int(piece.lstrip("K")[:2])] = owner
                 # hotfix: cut off at 2 chars to ensure int() doesn't get garbage chars 
    return squares


def king_squares(game):
    """The squares that hold a king. The game remembers these even though the camera can't see them."""
    _, white_part, black_part = game.fen.split(":")
    pieces = white_part[1:].split(",") + black_part[1:].split(",")
    return {int(piece[1:]) for piece in pieces if piece.startswith("K")}


def whose_turn(game):
    return "human" if game.turn == HUMAN else "robot"


def find_move(game, seen):
    """The one legal move for whoever's turn it is that turns the game's board into what the camera sees.
    Gives None if no legal move does, or if more than one does and we can't tell which."""
    matches = []
    for move in game.legal_moves:
        after = game.copy()
        after.push(move)
        if read_squares(after) == seen:
            matches.append(move)
    if len(matches) == 1:
        return matches[0]
    return None
