import threading
import re

from pathlib import Path
import numpy as np
import roboticstoolbox as rtb
from spatialmath import SE3
import spatialgeometry as sg

from csc376_franky.motion_generator import RuckigMotionGenerator
from csc376_franky.robot_wrapper import RobotWrapper

from csc376_franky import Gripper
from csc376_franky import protocol

BOARD_STL = (
    Path(__file__).parent / ".." / "cad_models" / "stl" / "checker_board_support.stl"
).resolve()

EE_OFFSET = 0.015
Z_HOVER_OFFSET = 0.03
TABLE_Z_OFFSET = 0

DEFAULT_VEL_FACTOR = 0.02
DEFAULT_ACC_FACTOR = 0.01
DEFAULT_JER_FACTOR = 0.05

TRAJECTORY_TIME_DELTA = 0.01

GRIPPER_OPEN = 0.04
GRIPPER_CLOSE = 0.027

q_trajs: list[list[np.ndarray]] = []


def add_trajectory(
    panda_rtb_model,
    q_trajs,
    q_current,
    se3_target: SE3,
    relative_vel_factor,
    relative_acc_factor,
    relative_jerk_factor,
) -> None:
    """
    add a new trajectory to the trajectories
    only read q_start if q_trajs is empty
    """
    motion_generator = RuckigMotionGenerator()
    panda_rtb_model = rtb.models.Panda()
    if not q_trajs:
        q_start = q_current
    else:
        q_start = q_trajs[-1][-1]

    se3_start = panda_rtb_model.fkine(q_start)
    cartesian_traj, dt = motion_generator.calculate_cartesian_pose_trajectory(
        se3_start,
        se3_target,
        relative_vel_factor,
        relative_acc_factor,
        relative_jerk_factor,
    )
    q_traj = motion_generator.cartesian_pose_to_joint_trajectory(
        panda_rtb_model, q_start, cartesian_traj
    )
    q_trajs.append(q_traj)


def read_chess_coordinate(prompt="Enter a chessboard coordinate (e.g. a5): "):
    """Prompt until the user enters a valid square (a-h followed by 1-8)."""
    pattern = re.compile(r"^[a-h][1-8]$")

    while True:
        raw = input(prompt).strip().lower()

        if pattern.fullmatch(raw):
            print(f"User input: '{raw}'")
            return raw

        print(f"Invalid input '{raw}'. Use a letter a-h followed by a number 1-8.")


def move_gripper(
    robot: RobotWrapper,
    gripper: Gripper | None,
    target_width: float,
    speed: float,
    prompt: bool,
) -> None:
    if robot.visualizer:
        if prompt:
            input("Press enter, to move gripper in visualizer\n")
        robot.visualizer.move_gripper(target_width, speed)

    if gripper is not None:
        if prompt:
            yes_or_else = input(
                "To run on the real robot, type [yes], then press enter\n"
            )
            if yes_or_else != "yes":
                print("User did not type [yes], will not run on real robot")
                return
        gripper.move(target_width, speed)


def main():
    np.set_printoptions(precision=4, suppress=True)

    panda_rtb_model = rtb.models.Panda()
    board = sg.Mesh(
        str(BOARD_STL),
        pose=SE3(0.475, 0.0, -TABLE_Z_OFFSET),
        scale=0.001,
        color=(0.0, 1.0, 1.0, 1.0),
    )

    has_visualizer = True
    run_on_real = True

    q_start = np.array(protocol.HOME_JOINT_POSITIONS)

    robot = RobotWrapper(
        has_visualizer, run_on_real, panda_rtb_model, q_start
    )  # None: this station's miniPC

    gripper = None
    if run_on_real:
        gripper = Gripper()

    # HACK: Stop the rendering thread and add custom model
    # Restarts the rendering thread afterwards
    # Your IDE may not like this, as it forcably uses private methods. Fuck your IDE, it works
    viz = robot.visualizer
    viz._is_render_running = False
    viz._rtb_rendering_thread.join()
    viz.env.add_shape(board)
    viz._is_render_running = True
    viz._rtb_rendering_thread = threading.Thread(
        target=viz._RtbVisualizer__run_render_loop, daemon=True
    )
    viz._rtb_rendering_thread.start()

    # NOTE: home the actual panda if not simulation
    if robot.real_robot is not None:
        robot.real_robot.move_home(0.3)

    q_start = (
        robot.get_current_joint_positions()
    )  # if it is real, will get real robot position

    if robot.visualizer:
        robot.visualizer.move_gripper(GRIPPER_OPEN, 0.1)

    if gripper:
        gripper.move(GRIPPER_OPEN, 0.1)

    se3_start = panda_rtb_model.fkine(q_start)
    R_down = (SE3.Rz(0.0) * SE3.Rx(np.pi)).R
    # se3_home = SE3.Tx(0.15) * se3_start
    se3_home = SE3.Rt(R_down, [0.45, 0, 0.5])

    add_trajectory(
        panda_rtb_model,
        q_trajs,
        q_start,
        se3_home,
        DEFAULT_VEL_FACTOR,
        DEFAULT_ACC_FACTOR,
        DEFAULT_JER_FACTOR,
    )

    print("se3_start", panda_rtb_model.fkine(q_start))
    print("se3_targets", [panda_rtb_model.fkine(q[-1]) for q in q_trajs])

    # q_full, dt = calculate_trajectories(
    #     q_start,
    #     se3_start,
    #     [se3_target],
    #     DEFAULT_VEL_FACTOR,
    #     DEFAULT_ACC_FACTOR,
    #     DEFAULT_JER_FACTOR,
    #     panda_rtb_model,
    # )

    q_full = np.vstack(q_trajs)

    if robot.visualizer:
        robot.visualizer.run_joint_trajectory(q_full, TRAJECTORY_TIME_DELTA)

    if robot.real_robot:
        robot.real_robot.run_joint_trajectory(q_full, TRAJECTORY_TIME_DELTA)

    q_trajs.clear()

    # actual start

    pickup_coordinate_str = read_chess_coordinate(
        prompt="Enter chessboard coordinate to pickup checker (e.g. a5): "
    )

    q_start = (
        robot.get_current_joint_positions()
    )  # if it is real, will get real robot position
    se3_start = panda_rtb_model.fkine(q_start)

    # first lower to hover height, at the middle of the board
    R_down = (SE3.Rz(0.0) * SE3.Rx(np.pi)).R
    se3_target = SE3.Rt(
        R_down, [0.475, 0, -TABLE_Z_OFFSET + 0.05 + EE_OFFSET + Z_HOVER_OFFSET]
    )

    if pickup_coordinate_str[0] <= "d":
        se3_target = (
            SE3.Ty(-0.04 * (ord("d") - ord(pickup_coordinate_str[0])) - 0.02)
            * se3_target
        )
    else:
        se3_target = (
            SE3.Ty(0.04 * (ord(pickup_coordinate_str[0]) - ord("e")) + 0.02)
            * se3_target
        )

    if int(pickup_coordinate_str[1]) <= 4:
        se3_target = (
            SE3.Tx(0.04 * (4 - int(pickup_coordinate_str[1])) + 0.02) * se3_target
        )
    else:
        se3_target = (
            SE3.Tx(0.04 * (5 - int(pickup_coordinate_str[1])) - 0.02) * se3_target
        )

    # se3_targets.append(se3_target)
    add_trajectory(
        panda_rtb_model,
        q_trajs,
        q_start,
        se3_target,
        DEFAULT_VEL_FACTOR,
        DEFAULT_ACC_FACTOR,
        DEFAULT_JER_FACTOR,
    )

    # se3_target = SE3.Tz(-Z_HOVER_OFFSET) * se3_target
    # se3_targets.append(se3_target)

    print("q_start", q_start)
    print("se3_start", panda_rtb_model.fkine(q_start))
    print("se3_targets", [panda_rtb_model.fkine(q[-1]) for q in q_trajs])

    # q_full, dt = calculate_trajectories(
    #     q_start,
    #     se3_start,
    #     se3_targets,
    #     DEFAULT_VEL_FACTOR,
    #     DEFAULT_ACC_FACTOR,
    #     DEFAULT_JER_FACTOR,
    #     panda_rtb_model,
    # )
    q_full = np.vstack(q_trajs)
    q_trajs.clear()
    robot.run_joint_trajectory(q_full, TRAJECTORY_TIME_DELTA)

    input("Press enter to grab checker piece")

    q_start = (
        robot.get_current_joint_positions()
    )  # if it is real, will get real robot position
    se3_start = panda_rtb_model.fkine(q_start)

    se3_target = SE3.Tz(-Z_HOVER_OFFSET) * se3_start

    add_trajectory(
        panda_rtb_model,
        q_trajs,
        q_start,
        se3_target,
        DEFAULT_VEL_FACTOR,
        DEFAULT_ACC_FACTOR,
        DEFAULT_JER_FACTOR,
    )

    q_full = np.vstack(q_trajs)
    q_trajs.clear()
    if robot.visualizer:
        robot.visualizer.run_joint_trajectory(q_full, TRAJECTORY_TIME_DELTA)
    if robot.real_robot:
        robot.real_robot.run_joint_trajectory(q_full, TRAJECTORY_TIME_DELTA)

    move_gripper(robot, gripper, GRIPPER_CLOSE, 0.1, prompt=False)

    q_start = (
        robot.get_current_joint_positions()
    )  # if it is real, will get real robot position
    se3_start = panda_rtb_model.fkine(q_start)

    se3_target = SE3.Tz(Z_HOVER_OFFSET) * se3_start

    add_trajectory(
        panda_rtb_model,
        q_trajs,
        q_start,
        se3_target,
        DEFAULT_VEL_FACTOR,
        DEFAULT_ACC_FACTOR,
        DEFAULT_JER_FACTOR,
    )

    q_full = np.vstack(q_trajs)
    q_trajs.clear()
    if robot.visualizer:
        robot.visualizer.run_joint_trajectory(q_full, TRAJECTORY_TIME_DELTA)
    if robot.real_robot:
        robot.real_robot.run_joint_trajectory(q_full, TRAJECTORY_TIME_DELTA)

    placement_coordinate_str = read_chess_coordinate(
        prompt="Enter chessboard coordinate to place checker (e.g. a5): "
    )

    q_start = (
        robot.get_current_joint_positions()
    )  # if it is real, will get real robot position
    se3_start = panda_rtb_model.fkine(q_start)

    se3_target = (
        SE3.Ty(
            0.04 * (ord(placement_coordinate_str[0]) - ord(pickup_coordinate_str[0]))
        )
        * se3_start
    )

    se3_target = (
        SE3.Tx(
            -0.04 * (ord(placement_coordinate_str[1]) - ord(pickup_coordinate_str[1]))
        )
        * se3_target
    )

    add_trajectory(
        panda_rtb_model,
        q_trajs,
        q_start,
        se3_target,
        DEFAULT_VEL_FACTOR,
        DEFAULT_ACC_FACTOR,
        DEFAULT_JER_FACTOR,
    )

    print("q_start", q_start)
    print("se3_start", panda_rtb_model.fkine(q_start))
    print("se3_targets", [panda_rtb_model.fkine(q[-1]) for q in q_trajs])

    q_full = np.vstack(q_trajs)
    q_trajs.clear()
    robot.run_joint_trajectory(q_full, TRAJECTORY_TIME_DELTA)

    input("Press enter to release checker piece")

    q_start = (
        robot.get_current_joint_positions()
    )  # if it is real, will get real robot position
    se3_start = panda_rtb_model.fkine(q_start)

    se3_target = SE3.Tz(-Z_HOVER_OFFSET) * se3_start

    add_trajectory(
        panda_rtb_model,
        q_trajs,
        q_start,
        se3_target,
        DEFAULT_VEL_FACTOR,
        DEFAULT_ACC_FACTOR,
        DEFAULT_JER_FACTOR,
    )

    q_full = np.vstack(q_trajs)
    q_trajs.clear()
    if robot.visualizer:
        robot.visualizer.run_joint_trajectory(q_full, TRAJECTORY_TIME_DELTA)
    if robot.real_robot:
        robot.real_robot.run_joint_trajectory(q_full, TRAJECTORY_TIME_DELTA)

    move_gripper(robot, gripper, GRIPPER_OPEN, 0.1, prompt=False)

    q_start = (
        robot.get_current_joint_positions()
    )  # if it is real, will get real robot position
    se3_start = panda_rtb_model.fkine(q_start)

    se3_target = SE3.Tz(Z_HOVER_OFFSET) * se3_start

    add_trajectory(
        panda_rtb_model,
        q_trajs,
        q_start,
        se3_target,
        DEFAULT_VEL_FACTOR,
        DEFAULT_ACC_FACTOR,
        DEFAULT_JER_FACTOR,
    )

    add_trajectory(
        panda_rtb_model,
        q_trajs,
        q_start,
        se3_home,
        DEFAULT_VEL_FACTOR,
        DEFAULT_ACC_FACTOR,
        DEFAULT_JER_FACTOR,
    )

    q_full = np.vstack(q_trajs)
    q_trajs.clear()
    if robot.visualizer:
        robot.visualizer.run_joint_trajectory(q_full, TRAJECTORY_TIME_DELTA)
    if robot.real_robot:
        robot.real_robot.run_joint_trajectory(q_full, TRAJECTORY_TIME_DELTA)

    input("Movement completed, press enter to quit")

    return robot


if __name__ == "__main__":
    robot = main()
    robot.stop()
