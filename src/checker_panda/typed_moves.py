"""Stands in for CheckerVision when there's no camera, so the game can run in the sim at home.
The human's moves are typed in the terminal instead of read from the board.
"""
from draughts import AmericanBoard, Color, Move


class TypedMoves:
    def __init__(self) -> None:
        self.game = AmericanBoard(turn=Color.BLACK)  # the human plays dark and moves first

    def wait_for_start(self) -> None:
        print("No camera. Type your moves like 11-15 or 17x10x1.")

    def wait_for_move(self) -> Move:
        """Ask for a move until a legal one is typed, then play it in the game and return it."""
        while True:
            print(self.game)
            legal = {str(move): move for move in self.game.legal_moves}
            print("Legal moves:", ", ".join(legal))
            typed = input("Your move: ").strip()
            if typed in legal:
                self.game.push(legal[typed])
                return legal[typed]
            print(f"{typed} isn't a legal move.")

    def stop(self) -> None:
        pass
