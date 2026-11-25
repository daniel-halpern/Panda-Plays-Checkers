from checker_panda.checker_robot import CheckerRobot

GRIPPER_OPEN = 0.04
GRIPPER_SPEED = 0.1


def main() -> CheckerRobot:
    robot = CheckerRobot(has_visualizer=True, run_on_real=False)

    robot.reset_position()
    robot.move_gripper(GRIPPER_OPEN, GRIPPER_SPEED, sim_prompt=False, real_prompt=False)

    input("Movement completed, press [Enter] to quit")

    return robot


if __name__ == "__main__":
    robot = main()
    robot.stop()
