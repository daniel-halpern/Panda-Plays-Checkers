import threading
import re
from csc376_franky import motion_generator
import numpy as np
import roboticstoolbox as rtb
import spatialgeometry as sg

from pathlib import Path
from spatialmath import SE3

from csc376_franky import Gripper
from csc376_franky import protocol
from csc376_franky.client import FrankaJointTrajectoryController
from csc376_franky.motion_generator import RuckigMotionGenerator
from csc376_franky.visualizer import RtbVisualizer


BOARD_STL = (
    Path(__file__).parent
    / ".."
    / ".."
    / "cad_models"
    / "stl"
    / "checker_board_support.stl"
).resolve()

TABLE_Z_OFFSET = 0

GRIPPER_OPEN = 0.04
GRIPPER_CLOSE = 0.027


class CheckerRobot:
    """
    Generates the joint trajectory
    Runs the trajectory in Swift preview, then on the real robot

    Based on RobotWrapper
    """

    panda_rtb_model: rtb.models.Panda
    real_robot: FrankaJointTrajectoryController | None
    visualizer: RtbVisualizer | None
    gripper: Gripper
    board: sg.Mesh
    se3_home: SE3
    q_current: np.ndarray
    q_trajs: list[list[np.ndarray]]

    def __init__(
        self,
        has_visualizer: bool,
        run_on_real: bool,
        ip_address: str | None = None,
    ) -> None:
        np.set_printoptions(precision=4, suppress=True)
        q_start = np.array(protocol.HOME_JOINT_POSITIONS)

        self.panda_rtb_model = rtb.models.Panda()

        R_down = (SE3.Rz(0.0) * SE3.Rx(np.pi)).R
        self.se3_home = SE3.Rt(R_down, [0.45, 0, 0.5])

        self.q_trajs = []

        # ip_address is the station's miniPC (the robot server), not the robot;
        # None means the default, 192.168.1.100 or $CSC376_ROBOT_HOST.
        self.real_robot = None
        if run_on_real:
            self.real_robot = FrankaJointTrajectoryController(ip_address)
            q_start = self.real_robot.get_current_joint_positions()

            self.gripper = Gripper()

        self.visualizer = None
        if has_visualizer:
            self.visualizer = RtbVisualizer(
                self.panda_rtb_model, q_start, real_robot=self.real_robot
            )

            self.board = sg.Mesh(
                str(BOARD_STL),
                pose=SE3(0.475, 0.0, -TABLE_Z_OFFSET),
                scale=0.001,
                color=(0.0, 1.0, 1.0, 1.0),
            )

            viz = self.visualizer
            viz._is_render_running = False
            viz._rtb_rendering_thread.join()
            viz.env.add_shape(self.board)
            viz._is_render_running = True
            viz._rtb_rendering_thread = threading.Thread(
                target=viz._RtbVisualizer__run_render_loop, daemon=True
            )
            viz._rtb_rendering_thread.start()

        self.q_current = q_start

        return

    def stop(self) -> None:
        if self.visualizer:
            self.visualizer.stop()
        if self.real_robot:
            self.real_robot.close()

    def get_current_joint_positions(self) -> np.ndarray:
        if self.real_robot:
            return self.real_robot.get_current_joint_positions()
        if self.visualizer:
            return self.visualizer.q
        return np.array([])

    def get_current_se3(self) -> SE3:
        return self.panda_rtb_model.fkine(self.get_current_joint_positions())

    def add_trajectory(
        self,
        se3_target: SE3,
        relative_vel_factor,
        relative_acc_factor,
        relative_jerk_factor,
    ) -> None:
        """
        add a new trajectory to the current trajectories
        """
        motion_generator = RuckigMotionGenerator()
        if not q_trajs:
            q_start = self.q_current
        else:
            q_start = self.q_trajs[-1][-1]

        se3_start = self.panda_rtb_model.fkine(q_start)
        cartesian_traj, dt = motion_generator.calculate_cartesian_pose_trajectory(
            se3_start,
            se3_target,
            relative_vel_factor,
            relative_acc_factor,
            relative_jerk_factor,
        )
        q_traj = motion_generator.cartesian_pose_to_joint_trajectory(
            self.panda_rtb_model, q_start, cartesian_traj
        )
        self.q_trajs.append(q_traj)

        return

    def run_joint_trajectory(
        self, sim_prompt: bool = False, real_prompt: bool = False
    ) -> None:
        """
        run the trajectories in the trajectory queue
        prompt booleans controls whether it will ask for confirmation before execution or not
        """
        return

    def move_gripper(
        self, target_width: float, speed: float, sim_prompt: bool, real_prompt: bool
    ) -> None:
        """
        move the gripper to the target_width with the given speed
        prompt booleans controls whether it will ask for confirmation before execution or not
        """
        return

    def reset_position(self) -> None:
        """
        return to the defined defualt position (where the camera takes photo and waits for next instruction
        """
        return

    def move_to_coord(
        self,
        coord_str: str,
        x_offset: float,
        y_offset: float,
        relative_vel_factor,
        relative_acc_factor,
        relative_jerk_factor,
    ) -> None:
        """
        move end-effector to the given chessboard coordinate, with the given velocity,
        acceleration, and jerk factor

        caller can provide a custom offset from the coordinate

        chessboard coordinate goes from a1 to h8
        """
        return

    def pickup_checker_piece(self) -> None:
        return

    def release_checker_piece(self) -> None:
        return
