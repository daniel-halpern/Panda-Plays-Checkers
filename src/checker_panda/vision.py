"""The camera side of the game, as one class for __main__.py.

    vision = CheckerVision()
    vision.wait_for_start()          waits until the start position is on the board
    move = vision.wait_for_move()    waits until a move is made and held still, then returns it
    str(move)                        the move as text, like "11-15" or "9x18x27"
    vision.game                      the game so far, a py-draughts AmericanBoard (turn, legal_moves, game_over)
    vision.stop()

Squares are numbered 1 to 32. The board window shows each square's number.
The library's own move.square_list and move.captured_list count squares from 0, so add 1 to match.
The human plays dark and moves first. After the robot moves, push its move into vision.game,
then call wait_for_move again for the human's next move.
In the windows, h flips them left to right and v top to bottom. Ctrl+C in the terminal stops.

The real work is in the vision/ folder at the top of the repo. See vision/watch_game.py.
"""
import sys
from pathlib import Path

import cv2
from draughts import Move

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "vision"))
from camera import open_camera, grab, close_camera
from watch_game import GameWatcher, show_windows


class CheckerVision:
    def __init__(self) -> None:
        self.camera = open_camera()
        self.watcher = GameWatcher()
        self.game = self.watcher.game
        self.left_right = False
        self.top_bottom = False
        print(self.watcher.status)

    def look(self) -> None:
        """Take one camera picture, update the game, and show the windows."""
        image = grab(self.camera)
        message = self.watcher.look(image)
        if message is not None:
            print(message)
        show_windows(image, self.watcher, self.left_right, self.top_bottom)

        key = cv2.waitKey(1)
        if key == ord("h"):
            self.left_right = not self.left_right
        if key == ord("v"):
            self.top_bottom = not self.top_bottom

    def wait_for_start(self) -> None:
        while self.watcher.way is None:
            self.look()

    def wait_for_move(self) -> Move:
        """Wait until the camera sees a new legal move held still on the board, and return it.
        Readings from before are thrown away, since the robot may have moved pieces since then."""
        self.watcher.readings = []
        moves_so_far = len(self.game._moves_stack)
        while len(self.game._moves_stack) == moves_so_far:
            self.look()
        return self.game._moves_stack[-1]

    def stop(self) -> None:
        close_camera(self.camera)
        cv2.destroyAllWindows()
