import numpy as np
import re
import argparse

from checker_panda.checker_robot import CheckerRobot
from spatialmath import SE3

GRIPPER_OPEN = 0.04
GRIPPER_CLOSE = 0.027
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

    robot.reset_position(0.2, real_prompt=real_prompt)
    robot.gripper_open()

    coord = read_chess_coordinate(
        "Enter a chessboard coordinate to flip the checker (e.g. a5): "
    )

    # robot.move_to_coord(coord, relative_vel_factor=0.2)
    # robot.pickup_checker_piece()

    # se3_target = SE3.Ty(0.195) * robot.se3_board_centre
    # # se3_target = SE3.Tz(0.03) * se3_target
    # se3_target = se3_target * SE3.Rz(-np.pi / 2)
    # robot.add_trajectory(se3_target, relative_vel_factor=0.2)

    # se3_target = se3_target * SE3.Ry(np.pi / 2)
    # robot.add_trajectory(se3_target, relative_vel_factor=0.2)

    # se3_target = se3_target * SE3.Tx(-0.01)
    # print("checker placement:")
    # robot.add_trajectory(se3_target, relative_vel_factor=0.2)
    # robot.run_joint_trajectories(sim_prompt=False, real_prompt=True)
    # robot.gripper_open()

    # # se3_target = se3_target * SE3.Ry(np.pi / 2)
    # # robot.add_trajectory(se3_target, relative_vel_factor=0.2)

    # se3_target = se3_target * SE3.Ry(-np.pi)
    # robot.add_trajectory(se3_target, relative_vel_factor=0.2)

    # se3_target = se3_target * SE3.Tz(-0.011)
    # se3_target = se3_target * SE3.Tx(0.018)
    # robot.add_trajectory(se3_target, relative_vel_factor=0.2)

    # robot.run_joint_trajectories(sim_prompt=False, real_prompt=True)
    # robot.gripper_grasp(GRIPPER_CLOSE, DEFAULT_GRIPPER_SPEED)

    # se3_target = se3_target * SE3.Tx(-0.05)
    # robot.add_trajectory(se3_target, relative_vel_factor=0.2)
    # se3_target = se3_target * SE3.Ry(np.pi / 2)
    # se3_target = se3_target * SE3.Rz(np.pi / 2)
    # robot.add_trajectory(se3_target, relative_vel_factor=0.2)
    # robot.run_joint_trajectories(sim_prompt=False, real_prompt=True)

    # robot.move_to_coord(coord, relative_vel_factor=0.2)
    # robot.release_checker_piece()

    robot.flip_checker_piece(coord, relative_vel_factor=0.08)

    input("Movement completed, press [Enter] to quit")

    return robot


if __name__ == "__main__":
    robot = main()
    robot.stop()
