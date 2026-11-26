"""The camera side of the game, as one class for __main__.py.

    vision = CheckerVision()
    vision.wait_for_start()          waits until the start position is on the board
    move = vision.wait_for_move()    waits until a move is made and held still, then returns it
    move.steps_move                  the squares the piece went through, like [11, 16] or [9, 18, 27]
    move.captures                    the squares of the pieces it jumped, like [14, 23]
    vision.game                      the game so far, a pydraughts Board (whose turn, legal moves, is_over)
    vision.stop()

Squares are numbered 1 to 32. The board window shows each square's number.
The human plays dark and moves first. After the robot moves, call wait_for_move again.
The camera then confirms the arm really made the move before it's the human's turn.
In the windows, h flips them left to right and v top to bottom. Ctrl+C in the terminal stops.

The real work is in the vision/ folder at the top of the repo. See vision/watch_game.py.
"""
import sys
from pathlib import Path

import cv2
from draughts.core.move import StandardMove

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

    def wait_for_move(self) -> StandardMove:
        """Wait until the camera sees a new legal move held still on the board, and return it."""
        moves_so_far = len(self.game.move_stack)
        while len(self.game.move_stack) == moves_so_far:
            self.look()
        return self.game.move_stack[-1]

    def stop(self) -> None:
        close_camera(self.camera)
        cv2.destroyAllWindows()
