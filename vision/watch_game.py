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


def main():
    """Watch a game played by hand under the camera and print each move as it's made.
    Play both sides yourself for now. Later the robot makes the light side's moves.
    The board can lie any way round. The start position shows which way it is, and that's kept for the game."""
    camera = open_camera()
    game = new_game()
    expected = read_squares(game)
    way = None
    ways = []
    readings = []
    last_complaint = None
    last_reason = None
    frame_count = 0
    status = "Set up the start position"
    print(status + ". Press q to quit.")

    while not game.is_over():
        image = grab(camera)
        pieces = find_board_pieces(image)
        frame_count = frame_count + 1

        if way is None:
            ways = (ways + [None if pieces is None else find_way(pieces)])[-STILL_FRAMES:]
            way = still_reading(ways)
            if way is not None:
                status = "Game started. Human (dark) to move"
                print(status)
            elif frame_count % 30 == 0:
                reason = why_not_start(pieces)
                if reason != last_reason:
                    print(reason)
                    last_reason = reason
        else:
            readings = (readings + [None if pieces is None else label_squares(pieces, way)])[-STILL_FRAMES:]
            still = still_reading(readings)
            if still is not None and still != expected and still != last_complaint:
                move = find_move(game, still)
                if move is None:
                    print(f"That isn't a legal move for the {whose_turn(game)}. Finish the move or put the board back.")
                    last_complaint = still
                else:
                    mover = whose_turn(game)
                    game.push(move)
                    expected = read_squares(game)
                    status = f"{mover} moved {move.pdn_move}. {whose_turn(game)} to move"
                    print(status)

        camera_view, board_view = annotate(image)
        cv2.putText(camera_view, status, (20, 700), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)
        cv2.imshow("camera", camera_view)
        if board_view is not None:
            cv2.imshow("board", board_view)
        if cv2.waitKey(1) == ord("q"):
            break

    if game.winner() == HUMAN:
        print("Game over. The human wins.")
    elif game.winner() == ROBOT:
        print("Game over. The robot wins.")
    elif game.is_over():
        print("Game over. It's a draw.")
    close_camera(camera)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
