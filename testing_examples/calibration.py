import argparse
import numpy as np

from checker_panda.checker_robot import CheckerRobot
from spatialmath import SE3

GRIPPER_OPEN = 0.04
GRIPPER_CLOSE = 0.027
DEFAULT_GRIPPER_SPEED = 0.1

VEL_FACTOR = 0.08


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
    robot.move_gripper(
        0.052, DEFAULT_GRIPPER_SPEED, sim_prompt=False, real_prompt=real_prompt
    )
    se3_target = robot.se3_board_centre
    se3_target = SE3.Tz(-0.08) * se3_target
    robot.add_trajectory(se3_target, VEL_FACTOR)
    robot.run_joint_trajectories(real_prompt=real_prompt)

    input("Press [Enter] to go to next position")

    se3_target = se3_target * SE3.Rz(-np.pi / 2)
    robot.add_trajectory(se3_target, VEL_FACTOR)
    robot.run_joint_trajectories(real_prompt=real_prompt)

    input("Press [Enter] to go to next position")

    se3_target = SE3.Ty(0.206) * robot.se3_board_centre
    se3_target = se3_target * SE3.Rz(-np.pi / 2)
    se3_target = se3_target * SE3.Ry(-np.pi / 2)
    se3_target = se3_target * SE3.Tx(0.028)
    robot.add_trajectory(se3_target, VEL_FACTOR)
    robot.run_joint_trajectories(real_prompt=real_prompt)

    robot.move_gripper(GRIPPER_CLOSE, sim_prompt=False, real_prompt=real_prompt)

    input("Press [Enter] to go to next position")

    robot.gripper_open()
    robot.reset_position(VEL_FACTOR, real_prompt=real_prompt)

    input("Movement completed, press [Enter] to quit")

    return robot


if __name__ == "__main__":
    robot = main()
    robot.stop()
