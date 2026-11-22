"""Watches a real game through the camera and prints each move as it's made.

This is the file the rest of the project uses. GameWatcher takes one camera picture at a time.
watcher.game is the game so far, with the board, whose turn it is, and the legal moves.
    python watch_game.py      play both sides by hand for now
"""
import cv2

from camera import open_camera, grab, close_camera
from board_state import STILL_FRAMES, find_board_pieces, find_way, label_squares, still_reading
from live_check import annotate
from moves import HUMAN, ROBOT, new_game, read_squares, whose_turn, find_move


def why_not_start(pieces):
    """In words, why these pieces don't read as the start position."""
    if pieces is None:
        return "No board found."
    colours = [piece["colour"] for piece in pieces]
    dark = colours.count("dark")
    light = colours.count("light")
    if dark != 12 or light != 12:
        return f"I see {dark} dark and {light} light pieces. The start position has 12 of each."
    return ("I see 12 of each, but not in a start position. Each side needs its pieces on the first three rows "
            "on its own side, all on squares of the same colour.")


def game_over_message(game):
    if game.winner() == HUMAN:
        return "Game over. The human wins."
    if game.winner() == ROBOT:
        return "Game over. The robot wins."
    return "Game over. It's a draw."


class GameWatcher:
    """Follows a game from camera pictures, given one picture at a time.
    It first waits for the start position, which also shows which way round the board is lying.
    After that, each time the board holds still in a new position, it works out which legal move was made."""

    def __init__(self):
        self.game = new_game()
        self.expected = read_squares(self.game)
        self.way = None
        self.ways = []
        self.reasons = []
        self.readings = []
        self.last_message = None
        self.status = "Set up the start position"

    def look(self, image):
        """Take in one camera picture. Returns a message when something new happens, otherwise None."""
        pieces = find_board_pieces(image)
        if self.way is None:
            return self.wait_for_start(pieces)
        return self.watch_for_move(pieces)

    def wait_for_start(self, pieces):
        self.ways = (self.ways + [None if pieces is None else find_way(pieces)])[-STILL_FRAMES:]
        self.way = still_reading(self.ways)
        if self.way is not None:
            self.status = "Game started. Human (dark) to move"
            return self.status
        self.reasons = (self.reasons + [why_not_start(pieces)])[-STILL_FRAMES:]
        return self.new_message(still_reading(self.reasons))

    def watch_for_move(self, pieces):
        self.readings = (self.readings + [None if pieces is None else label_squares(pieces, self.way)])[-STILL_FRAMES:]
        still = still_reading(self.readings)
        if still is None:
            return None
        if still == self.expected:
            self.last_message = None
            return None
        move = find_move(self.game, still)
        if move is None:
            return self.new_message(f"That isn't a legal move for the {whose_turn(self.game)}. "
                                    "Finish the move or put the board back.")
        mover = whose_turn(self.game)
        self.game.push(move)
        self.expected = read_squares(self.game)
        if self.game.is_over():
            self.status = game_over_message(self.game)
        else:
            self.status = f"{mover} moved {move.pdn_move}. {whose_turn(self.game)} to move"
        return self.status

    def new_message(self, message):
        """The message, unless it's the same one as last time, so nothing gets printed over and over."""
        if message is None or message == self.last_message:
            return None
        self.last_message = message
        return message


def main():
    """Watch a game played by hand under the camera and print each move as it's made.
    Play both sides yourself for now. Later the robot makes the light side's moves."""
    camera = open_camera()
    watcher = GameWatcher()
    print(watcher.status + ". Press q to quit.")

    while not watcher.game.is_over():
        image = grab(camera)
        message = watcher.look(image)
        if message is not None:
            print(message)

        camera_view, board_view = annotate(image)
        cv2.putText(camera_view, watcher.status, (20, 700), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
        cv2.imshow("camera", camera_view)
        if board_view is not None:
            cv2.imshow("board", board_view)
        if cv2.waitKey(1) == ord("q"):
            break

    close_camera(camera)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
