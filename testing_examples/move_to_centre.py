import argparse
import numpy as np

from checker_panda.checker_robot import CheckerRobot
from spatialmath import SE3

GRIPPER_OPEN = 0.04
GRIPPER_CLOSE = 0.027
DEFAULT_GRIPPER_SPEED = 0.1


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
    robot.reset_position(0.2, real_prompt=real_prompt)
    robot.move_gripper(
        0.05, DEFAULT_GRIPPER_SPEED, sim_prompt=False, real_prompt=real_prompt
    )

    # define and add a target point, the method will compute the trajectory and add it
    # to the queue, you can also adjust the velocity, acceleration, and jerk for the
    # trajectories
    # se3_board_centre = SE3(0.48, -0.004, PICKUP_Z) * SE3.Rx(np.pi)
    # robot.add_trajectory(se3_board_centre, relative_vel_factor=0.06)

    # after adding enough trajectories, run them use sim_prompt and real_prompt to
    # control whether you want confimation before running
    # robot.run_joint_trajectories(sim_prompt=False, real_prompt=True)

    input("Movement completed, press [Enter] to quit")

    return robot


if __name__ == "__main__":
    robot = main()
    robot.stop()
