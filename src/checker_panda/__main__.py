from checker_panda.checker_robot import CheckerRobot
from checker_panda.vision import CheckerVision
import draughts

GRIPPER_OPEN = 0.04
GRIPPER_SPEED = 0.1

map_x = {
    5: "A",
    1: "B",
    6: "C",
    2: "D",
    7: "E",
    3: "F",
    8: "G",
    4: "H",
}

map_y = {
    1: 1,
    2: 1,
    3: 1,
    4: 1,
    5: 2,
    6: 2,
    7: 2,
    8: 2,
}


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

def find_move(game, seen):
    """The one legal move for whoever's turn it is that turns the game's board into what the camera sees.
    Gives None if no legal move does, or if more than one does and we can't tell which."""
    matches = []
    for move in game.legal_moves():
        after = game.copy()
        after.push(move)
        if read_squares(after) == seen:
            matches.append(move)
    if len(matches) == 1:
        return matches[0]
    return None

# translate vision's PDN notation into chess notation, used by Robot class
def vision_to_move(move) -> tuple[str, str]:
    move_str = move.pdn_move

    if "-" in move_str:
        move_type = "-"
    else:
        move_type = "x"

    temp = move_str.split(move_type)

    original_pos = int(temp[0])
    new_pos = int(temp[2])

    x_coord_a = map_x[original_pos % 8]
    #y_temp_a = map_y[round(original_pos / 8)
    # y_factor_a = round(original_pos / 8) * 2

    x_coord_b = map_x[new_pos % 8]
    # y_coord_b = round(int())


    coord_str_a = str(x_coord_a) #+ str(y_coord_a)
    coord_str_b = str(x_coord_b) #+ str(y_coord_b)
    return (coord_str_a, coord_str_b)

def main() -> CheckerRobot:
    # setup
    robot = CheckerRobot(has_visualizer=True, run_on_real=False)
    v = CheckerVision()
    robot.reset_position()
    robot.move_gripper(GRIPPER_OPEN, GRIPPER_SPEED, sim_prompt=False, real_prompt=False)

    input("Movement completed, press [Enter] to quit")

    game = draughts.Board(variant="english")
    v.wait_for_start() # ensure board is set up



    while not game.is_over(): # main game loop
        human_move = draughts.Move(v.wait_for_move()) # convert StandardMove into Move
        game.push(human_move) # update table representation

        robot_move = game.legal_moves()[0]
        coord_str = vision_to_move(robot_move)

        robot.move_to_coord(coord_str[0]) # move to old pos
        robot.pickup_checker_piece()


        robot.move_to_coord(coord_str[1]) # move to new pos
        robot.release_checker_piece()

    # exit process
    v.stop()
    return robot


if __name__ == "__main__":
    robot = main()
    robot.stop()
