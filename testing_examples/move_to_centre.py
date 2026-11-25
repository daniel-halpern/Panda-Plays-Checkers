import numpy as np

from checker_panda.checker_robot import CheckerRobot
from spatialmath import SE3

GRIPPER_OPEN = 0.04
GRIPPER_CLOSE = 0.027
DEFAULT_GRIPPER_SPEED = 0.1

TABLE_Z_OFFSET = -0.0123
SUPPORT_Z_OFFSET = 0.05
BOARD_THICKNESS = 0.0025
PICKUP_Z = TABLE_Z_OFFSET + SUPPORT_Z_OFFSET + BOARD_THICKNESS + 0.01


def main() -> CheckerRobot:
    robot = CheckerRobot(has_visualizer=True, run_on_real=False)

    # resets the robot position
    robot.reset_position()
    robot.move_gripper(
        GRIPPER_OPEN, DEFAULT_GRIPPER_SPEED, sim_prompt=False, real_prompt=False
    )

    # define and add a target point, the method will compute the trajectory and add it
    # to the queue, you can also adjust the velocity, acceleration, and jerk for the
    # trajectories
    se3_board_centre = SE3(0.475, 0, PICKUP_Z) * SE3.Rx(np.pi)
    robot.add_trajectory(se3_board_centre, relative_vel_factor=0.06)

    se3_target = SE3(0.0675, 0, 0.0802) * SE3.Rx(np.pi)
    robot.add_trajectory(se3_target, relative_vel_factor=0.06)

    # after adding enough trajectories, run them use sim_prompt and real_prompt to
    # control whether you want confimation before running
    robot.run_joint_trajectories(sim_prompt=True, real_prompt=True)

    input("Movement completed, press [Enter] to quit")

    return robot


if __name__ == "__main__":
    robot = main()
    robot.stop()
