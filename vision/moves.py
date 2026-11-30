"""The checkers rules, from the py-draughts library.

Compares what the camera sees with the game so far, and works out which legal move was made.
"""
from draughts import AmericanBoard, Color

# The game library calls the two sides black and white.
# The human plays the dark pieces, so the human is black, on squares 1 to 12 at the start, and moves first.
HUMAN = Color.BLACK
ROBOT = Color.WHITE


def new_game():
    """A new game of checkers. The library lets white move first unless told otherwise, so it's told."""
    return AmericanBoard(turn=HUMAN)


def pieces(game):
    """Every piece in the game as (owner, square, is_king), read from the library's FEN text.
    The FEN looks like [FEN "W:W21,K22:B5,9"], where the K marks a king."""
    _, white_part, black_part = game.fen.split('"')[1].split(":")
    found = []
    for part, owner in [(white_part, "robot"), (black_part, "human")]:
        for piece in part[1:].split(","):
            if piece:
                found.append((owner, int(piece.lstrip("K")), piece.startswith("K")))
    return found


def read_squares(game):
    """Every square labelled "empty", "human" or "robot", in the same format as board_state.read_board.
    Kings get the same label as ordinary pieces, because the camera can't tell them apart from above."""
    squares = {number: "empty" for number in range(1, 33)}
    for owner, square, _ in pieces(game):
        squares[square] = owner
    return squares


def king_squares(game):
    """The squares that hold a king. The game remembers these even though the camera can't see them."""
    return {square for _, square, is_king in pieces(game) if is_king}


def winner(game):
    """Who won a finished game: "human", "robot", or None for a draw. Whoever has no move left has lost."""
    if game.is_draw:
        return None
    return "robot" if game.turn == HUMAN else "human"


def move_squares(move):
    """The squares a move goes through, numbered 1 to 32 like everywhere else. The library counts from 0."""
    return [square + 1 for square in move.square_list]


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
