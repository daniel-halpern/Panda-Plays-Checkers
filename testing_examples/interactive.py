import re
import argparse

from numpy import real

from checker_panda.checker_robot import CheckerRobot

GRIPPER_OPEN = 0.04
GRIPPER_CLOSE = 0.0275
DEFAULT_GRIPPER_SPEED = 0.1


def read_chess_coordinate(prompt="Enter a chessboard coordinate (e.g. a5): ") -> str:
    """Prompt until the user enters a valid square (a-h followed by 1-8), or q"""
    pattern = re.compile(r"^[a-h][1-8]$")

    while True:
        raw = input(prompt).strip().lower()

        if raw[0] == "q":
            return "q"

        if pattern.fullmatch(raw):
            print(f"User input: '{raw}'")
            return raw

        print(f"Invalid input '{raw}'. Use a letter a-h followed by a number 1-8.")


def main(argv=None) -> CheckerRobot:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-sim", action="store_true", help="disable visulaizer")
    ap.add_argument(
        "--run-on-real", action="store_true", help="pass this to run on real panda"
    )
    ap.add_argument(
        "--no-prompt", action="store_true", help="disable verification prompt"
    )
    args = ap.parse_args(argv)
    robot = CheckerRobot(
        has_visualizer=False if args.no_sim else True,
        run_on_real=True if args.run_on_real else False,
    )

    real_prompt = False if args.no_prompt else True

    # resets the robot position
    # robot.reset_position()
    robot.move_gripper(
        GRIPPER_OPEN, DEFAULT_GRIPPER_SPEED, sim_prompt=False, real_prompt=real_prompt
    )

    while True:
        coord = read_chess_coordinate(
            "Enter a chessboard coordinate to pickup checker (e.g. a5): "
        )

        if coord == "q":
            break

        robot.move_to_coord(
            coord,
            x_offset=0,
            y_offset=0,
            relative_vel_factor=0.04,
            real_prompt=real_prompt,
        )
        robot.pickup_checker_piece()

        coord = read_chess_coordinate(
            "Enterr a chessboard coordinate to place checker (e.g. a5): "
        )

        if coord == "q":
            break

        robot.move_to_coord(
            coord,
            x_offset=0,
            y_offset=0,
            relative_vel_factor=0.04,
            real_prompt=real_prompt,
        )
        robot.release_checker_piece()

        robot.add_trajectory(robot.se3_home, 0.06)
        robot.run_joint_trajectories(False, real_prompt=real_prompt)

    input("Movement completed, press [Enter] to quit")

    return robot


if __name__ == "__main__":
    robot = main()
    robot.stop()
