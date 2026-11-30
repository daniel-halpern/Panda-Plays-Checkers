"""Watches a real game through the camera and prints each move as it's made.

This is the file the rest of the project uses. GameWatcher takes one camera picture at a time.
watcher.game is the game so far, with the board, whose turn it is, and the legal moves.
    python watch_game.py      play both sides by hand for now
"""
import cv2

from camera import open_camera, grab, close_camera
from board import CELL
from board_state import (OWNER, STILL_FRAMES, find_board_pieces, find_way, label_squares, square_number,
                         still_reading, turn_square)
from live_check import annotate
from moves import new_game, read_squares, king_squares, whose_turn, find_move, winner, move_squares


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
    if winner(game) is None:
        return "Game over. It's a draw."
    return f"Game over. The {winner(game)} wins."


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
        self.pieces = None

    def look(self, image):
        """Take in one camera picture. Returns a message when something new happens, otherwise None."""
        pieces = find_board_pieces(image)
        self.pieces = pieces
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
        # The robot's moves are added to the game from outside, so the position to expect is read fresh each time.
        self.expected = read_squares(self.game)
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
        if self.game.game_over:
            self.status = game_over_message(self.game)
        else:
            self.status = f"{mover} moved {move}. {whose_turn(self.game)} to move"
        return self.status

    def new_message(self, message):
        """The message, unless it's the same one as last time, so nothing gets printed over and over."""
        if message is None or message == self.last_message:
            return None
        self.last_message = message
        return message


def flip(image, left_right, top_bottom):
    """The picture flipped left to right, top to bottom, both, or neither."""
    if left_right:
        image = cv2.flip(image, 1)
    if top_bottom:
        image = cv2.flip(image, 0)
    return image


def draw_game(board_view, watcher, left_right, top_bottom):
    """Write each square's number on the flattened board, mark where the board differs from the game's position,
    and draw the last move.
    A red cross is a piece the game doesn't have there. A ring is a piece the game has there but the camera
    can't see, in the colour it should be. Fix those and the board is back to the game's position.
    The green arrow is the last move the game accepted. A gold K marks each king.
    If the board view is shown flipped, the marks are flipped too so they stay on the right squares."""
    if watcher.way is None or watcher.pieces is None:
        return board_view
    picture = board_view.copy()
    seen = {(piece["row"], piece["col"]): OWNER[piece["colour"]] for piece in watcher.pieces}
    centres = {}
    for shown_row in range(8):
        for shown_col in range(8):
            x = round((shown_col + 0.5) * CELL)
            y = round((shown_row + 0.5) * CELL)
            col = 7 - shown_col if left_right else shown_col
            row = 7 - shown_row if top_bottom else shown_row
            number = square_number(*turn_square(row, col, watcher.way))
            if number is not None:
                centres[number] = (x, y)
                should_be = watcher.expected[number]
                corner = (x - 36, y + 34)
                cv2.putText(picture, str(number), corner, cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4)
                cv2.putText(picture, str(number), corner, cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
            else:
                should_be = "empty"
            is_now = seen.get((row, col), "empty")
            if is_now == should_be:
                continue
            if is_now != "empty":
                cv2.line(picture, (x - 25, y - 25), (x + 25, y + 25), (0, 0, 255), 6)
                cv2.line(picture, (x - 25, y + 25), (x + 25, y - 25), (0, 0, 255), 6)
            if should_be != "empty":
                ring = (0, 0, 0) if should_be == "human" else (255, 255, 255)
                cv2.circle(picture, (x, y), 30, (0, 255, 255), 10)
                cv2.circle(picture, (x, y), 30, ring, 6)

    for number in king_squares(watcher.game):
        x, y = centres[number]
        cv2.putText(picture, "K", (x - 14, y + 14), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 0, 0), 8)
        cv2.putText(picture, "K", (x - 14, y + 14), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 215, 255), 3)

    if watcher.game._moves_stack:
        steps = [centres[number] for number in move_squares(watcher.game._moves_stack[-1])]
        for start, end in zip(steps, steps[1:]):
            cv2.arrowedLine(picture, start, end, (0, 255, 0), 5, tipLength=0.2)
    return picture


def show_windows(image, watcher, left_right, top_bottom):
    """Show the camera picture and the flattened board with the game drawn on.
    Flipping only changes what's shown. The game still reads the camera picture the right way round."""
    camera_view, board_view = annotate(flip(image, left_right, top_bottom))
    cv2.putText(camera_view, watcher.status, (20, 700), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
    cv2.imshow("camera", camera_view)
    if board_view is not None:
        cv2.imshow("board", draw_game(board_view, watcher, left_right, top_bottom))


def main():
    """Watch a game played by hand under the camera and print each move as it's made.
    Play both sides yourself for now. Later the robot makes the light side's moves."""
    camera = open_camera()
    watcher = GameWatcher()
    left_right = False
    top_bottom = False
    print(watcher.status + ". Press h to flip the windows left to right, v to flip them top to bottom, q to quit.")

    while not watcher.game.game_over:
        image = grab(camera)
        message = watcher.look(image)
        if message is not None:
            print(message)
        show_windows(image, watcher, left_right, top_bottom)

        key = cv2.waitKey(1)
        if key == ord("h"):
            left_right = not left_right
        if key == ord("v"):
            top_bottom = not top_bottom
        if key == ord("q"):
            break

    close_camera(camera)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
