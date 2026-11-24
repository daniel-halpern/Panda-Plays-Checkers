import threading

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
# TABLE_Z_OFFSET = 0.01275
TABLE_Z_OFFSET = 0


def calculate_trajectories(
    q_start,
    se3_start,
    se3_targets,
    relative_vel_factor,
    relative_acc_factor,
    relative_jerk_factor,
    panda_rtb_model,
) -> tuple[np.ndarray, float]:
    motion_generator = RuckigMotionGenerator()
    q_trajs = []
    se3_current = se3_start
    q_current = q_start
    dt = 0.1
    for se3_target in se3_targets:
        cartesian_traj, dt = motion_generator.calculate_cartesian_pose_trajectory(
            se3_current,
            se3_target,
            relative_vel_factor,
            relative_acc_factor,
            relative_jerk_factor,
        )
        q_traj = motion_generator.cartesian_pose_to_joint_trajectory(
            panda_rtb_model, q_current, cartesian_traj
        )
        q_trajs.append(q_traj)
        se3_current = se3_target
        q_current = q_traj[-1]

    return (np.vstack(q_trajs), dt)


def move_gripper(
    robot: RobotWrapper,
    gripper: Gripper,
    target_width: float,
    speed: float,
    run_on_real: bool,
) -> None:
    if robot.visualizer:
        input("Press enter, to move gripper in visualizer\n")
        robot.visualizer.move_gripper(target_width, speed)

    if run_on_real and gripper is not None:
        yes_or_else = input("To run on the real robot, type [yes], then press enter\n")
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
    # q_start = panda_rtb_model.qr

    # NOTE: this is the actual home configuration for move_home.py, panda_rtb_model.qr is the simulation default
    q_start = np.array(protocol.HOME_JOINT_POSITIONS)

    robot = RobotWrapper(
        has_visualizer, run_on_real, panda_rtb_model, q_start
    )  # None: this station's miniPC

    if run_on_real:
        gripper = Gripper()
    else:
        gripper = None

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
        robot.visualizer.move_gripper(0.07, 0.1)

    if gripper:
        gripper.move(0.07, 0.1)

    # relative_vel_factor = 0.02
    relative_vel_factor = 0.06
    relative_acc_factor = 0.01
    relative_jerk_factor = 0.05

    # III. Calculate SE3 goals
    se3_targets = []
    se3_start = panda_rtb_model.fkine(q_start)

    # NOTE: Move directly to coordinate instead of relative motion

    # Move to middle of the board
    R_down = (SE3.Rz(0.0) * SE3.Rx(np.pi)).R
    se3_target = SE3.Rt(
        R_down, [0.475, 0, 0.05 + EE_OFFSET + Z_HOVER_OFFSET - TABLE_Z_OFFSET]
    )
    se3_targets.append(se3_target)

    se3_target = SE3.Tz(-Z_HOVER_OFFSET) * se3_target
    se3_targets.append(se3_target)

    print("q_start", q_start)
    print("se3_start", se3_start)
    print("se3_targets", se3_targets)

    q_full, dt = calculate_trajectories(
        q_start,
        se3_start,
        se3_targets,
        relative_vel_factor,
        relative_acc_factor,
        relative_jerk_factor,
        panda_rtb_model,
    )
    robot.run_joint_trajectory(q_full, dt)

    move_gripper(robot, gripper, 0.027, 0.1, run_on_real)

    se3_targets = []
    se3_start = se3_target

    se3_target = SE3.Tz(Z_HOVER_OFFSET) * se3_target
    se3_targets.append(se3_target)

    # (Absolute) Move to four corners of the board
    se3_target = SE3.Rt(R_down, [0.335, 0.14, 0.05 + EE_OFFSET])
    se3_targets.append(se3_target)

    se3_target = SE3.Rt(R_down, [0.335, -0.14, 0.05 + EE_OFFSET])
    se3_targets.append(se3_target)

    se3_target = SE3.Rt(R_down, [0.615, -0.14, 0.05 + EE_OFFSET])
    se3_targets.append(se3_target)

    se3_target = SE3.Rt(R_down, [0.615, 0.14, 0.05 + EE_OFFSET])
    se3_targets.append(se3_target)

    # (Relative) Move to four corners of board
    # se3_target = SE3(-0.14, 0.14, 0) * se3_target
    # se3_target = SE3.Tx(-0.14) * SE3.Ty(0.14) * se3_target
    # se3_targets.append(se3_target)

    # se3_target = SE3.Ty(-0.28) * se3_target
    # se3_targets.append(se3_target)

    # se3_target = SE3.Tx(0.28) * se3_target
    # se3_targets.append(se3_target)

    # se3_target = SE3.Ty(0.28) * se3_target
    # se3_targets.append(se3_target)

    # se3_target = SE3.Tx(-0.28) * se3_target
    # se3_targets.append(se3_target)

    # se3_target = SE3.Tz(-Z_HOVER_OFFSET) * se3_target
    # se3_targets.append(se3_target)

    # print("q_start", q_start)
    print("se3_start", se3_start)
    print("se3_targets", se3_targets)

    # NOTE: full path execution for one confirmation
    q_full, dt = calculate_trajectories(
        q_start,
        se3_start,
        se3_targets,
        relative_vel_factor,
        relative_acc_factor,
        relative_jerk_factor,
        panda_rtb_model,
    )
    robot.run_joint_trajectory(q_full, dt)

    if robot.visualizer:
        robot.visualizer.move_gripper(0.07, 0.1)

    if gripper:
        gripper.move(0.07, 0.1)

    # NOTE: view final position before it quits
    input("Movement completed, press enter to quit")

    return robot


if __name__ == "__main__":
    robot = main()
    robot.stop()  # Makes sure render thread ends
