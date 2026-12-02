import draughts
from checker_panda.checker_robot import CheckerRobot
from checker_panda.vision import CheckerVision
from checker_panda.typed_moves import TypedMoves
from draughts import SimpleEngine, Board
from math import ceil
import argparse

GRIPPER_OPEN = 0.04
GRIPPER_SPEED = 0.1

VELOCITY_FACTOR = 0.2

ai_engine = SimpleEngine(time_limit=2.0)

map_x = {
    5: "H",
    1: "G",
    6: "F",
    2: "E",
    7: "D",
    3: "C",
    0: "B",
    4: "A",
}

robot: CheckerRobot



def read_squares(game):
    """Every square labelled "empty", "human" or "robot", in the same format as board_state.read_board.
    Kings get the same label as ordinary pieces, because the camera can't tell them apart from above."""
    squares = {number: "empty" for number in range(1, 33)}
    _, white_part, black_part = game.fen.split(":")
    for part, owner in [(white_part, "robot"), (black_part, "human")]:
        for piece in part[1:].split(","):
            if piece:
                squares[int(piece.lstrip("K"))] = owner
    return squares


def find_move(game: draughts.Board, seen):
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


# translate vision's PDN notation into chess notation, used by Robot class
# return tuple of original coords, new coords
def vision_to_move(move: draughts.Move) -> tuple[str, str]:
    move_str = str(move)

    if "-" in move_str:
        move_type = "-"
    else:
        move_type = "x"

    temp = move_str.split(move_type)
    print(temp)

    original_pos = int(temp[0])
    new_pos = int(temp[-1]) # -1 because "chain move" formatted as axbxc

    x_coord_a = map_x[original_pos % 8]
    y_coord_a = ceil(original_pos / 4)

    x_coord_b = map_x[new_pos % 8]
    y_coord_b = ceil(new_pos / 4)

    coord_str_a = str(x_coord_a) + str(y_coord_a)
    coord_str_b = str(x_coord_b) + str(y_coord_b)
    return (coord_str_a, coord_str_b)


def discard(capture: int) -> None:
    robot.move_to_coord(single_translate(capture), relative_vel_factor=VELOCITY_FACTOR, real_prompt=False)
    robot.pickup_checker_piece()

    robot.move_to_coord("a1", y_offset=-0.1, relative_vel_factor=VELOCITY_FACTOR, real_prompt=False)
    # magic number yay!!! discard area lives here
    robot.gripper_open() # yeet
    return


# rather than translate a move i.e. axb or c-d,
# translate a single coordinate
def single_translate(move: int) -> str:
    move_str = ""
    x_coord_a = map_x[move % 8]
    y_coord_a = ceil(move / 4)

    move_str += str(x_coord_a)
    move_str += str(y_coord_a)
    return move_str


def main(argv=None) -> CheckerRobot:
    global robot
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-sim", action="store_true", help="disable visulaizer")
    ap.add_argument(
        "--run-on-real", action="store_true",
        help="pass this to run on real panda"
    )
    ap.add_argument(
        "--no-prompt", action="store_true", help="disable verification prompt"
    )
    ap.add_argument(
        "--type-moves", action="store_true", help="type the human's moves instead of using the camera"
    )
    args = ap.parse_args(argv)
    robot = CheckerRobot(
        has_visualizer=False if args.no_sim else True,
        run_on_real=True if args.run_on_real else False,
    )

    real_prompt = False if args.no_prompt else True


    # setup
    # robot = CheckerRobot(has_visualizer=True, run_on_real=False)
    v = TypedMoves() if args.type_moves else CheckerVision()
    #robot.reset_position(relative_vel_factor=VELOCITY_FACTOR, real_prompt=real_prompt)
    #robot.move_gripper(GRIPPER_OPEN, GRIPPER_SPEED, sim_prompt=False, real_prompt=False)

    # input("Movement completed, press [Enter] to quit")

    game: Board = v.game
    v.wait_for_start()  # ensure board is set up

    while not game.game_over:
        # main game loop
        robot.reset_position(relative_vel_factor=VELOCITY_FACTOR, real_prompt=real_prompt)
        robot.move_gripper(
            GRIPPER_OPEN, GRIPPER_SPEED, sim_prompt=False, real_prompt=real_prompt
        )

        human_move = v.wait_for_move()  # convert StandardMove into Move
        if game.game_over:
            break  # the human's move ended the game, so the robot has nothing to play

        robot_move = ai_engine.get_best_move(game)
        coord_str = vision_to_move(robot_move)

        robot.move_to_coord(
            coord_str[0], relative_vel_factor=VELOCITY_FACTOR, real_prompt=real_prompt
        )  # move to old pos
        robot.pickup_checker_piece()

        robot.move_to_coord(
            coord_str[1], relative_vel_factor=VELOCITY_FACTOR, real_prompt=real_prompt
        )  # move to new pos
        robot.release_checker_piece()

        game.push(robot_move) # update game board after robot move

        for capture in robot_move.captured_list:
            discard(capture+1) # avoid off by one error

        # the robot's piece became a king, so turn it over where it landed
        if robot_move.is_promotion:
            robot.reset_position(relative_vel_factor=VELOCITY_FACTOR, real_prompt=real_prompt)
            robot.flip_checker_piece(coord_str[1], relative_vel_factor=VELOCITY_FACTOR)

    # exit process
    v.stop()
    return robot


if __name__ == "__main__":
    robot = main()
    robot.stop()
