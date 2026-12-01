import threading
import numpy as np
import roboticstoolbox as rtb
import spatialgeometry as sg
import re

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

STAND_STL = (
    Path(__file__).parent / ".." / ".." / "cad_models" / "stl" / "flip_stand.stl"
).resolve()

TABLE_Z_OFFSET = -0.0123
SUPPORT_Z_OFFSET = 0.05
BOARD_THICKNESS = 0.0025
PICKUP_Z = TABLE_Z_OFFSET + SUPPORT_Z_OFFSET + BOARD_THICKNESS + 0.015
HOVER_Z_OFFSET = 0.06

GRIPPER_OPEN = 0.04
GRIPPER_CLOSE = 0.027
DEFAULT_GRIPPER_SPEED = 0.1
DEFAULT_GRIPPER_GRASP_FORCE = 10

DEFAULT_VEL_FACTOR = 0.02
DEFAULT_ACC_FACTOR = 0.01
DEFAULT_JER_FACTOR = 0.05

X_OFFSET = 0.006
Y_OFFSET = -0.004


class CheckerRobot:
    """
    Generates the joint trajectory
    Runs the trajectory in Swift preview, then on the real robot

    Based on RobotWrapper
    """

    panda_rtb_model: rtb.models.Panda
    real_robot: FrankaJointTrajectoryController | None
    visualizer: RtbVisualizer | None
    gripper: Gripper | None
    se3_home: SE3
    q_current: np.ndarray
    q_trajs: list[list[np.ndarray]]  # trajectory queue
    TRAJECTORY_TIME_DELTA: float = 0.01
    se3_board_centre: SE3 = SE3(
        0.475 + X_OFFSET, 0 + Y_OFFSET, PICKUP_Z + HOVER_Z_OFFSET
    ) * SE3.Rx(np.pi)

    def __init__(
        self,
        has_visualizer: bool,
        run_on_real: bool,
        ip_address: str | None = None,
    ) -> None:
        np.set_printoptions(precision=4, suppress=True)
        q_start = np.array(protocol.HOME_JOINT_POSITIONS)

        self.panda_rtb_model = rtb.models.Panda()
        self.real_robot = None
        self.visualizer = None
        self.gripper = None

        R_down = (SE3.Rz(0.0) * SE3.Rx(np.pi)).R
        self.se3_home = SE3.Rt(R_down, [0.45, 0, 0.5])

        self.q_trajs = []

        # ip_address is the station's miniPC (the robot server), not the robot;
        # None means the default, 192.168.1.100 or $CSC376_ROBOT_HOST.
        if run_on_real:
            self.real_robot = FrankaJointTrajectoryController(ip_address)
            q_start = self.real_robot.get_current_joint_positions()

            self.gripper = Gripper()

        if has_visualizer:
            self.visualizer = RtbVisualizer(
                self.panda_rtb_model, q_start, real_robot=self.real_robot
            )

            board = sg.Mesh(
                str(BOARD_STL),
                pose=SE3(0.475 + X_OFFSET, 0.0 + Y_OFFSET, TABLE_Z_OFFSET),
                scale=0.001,
                color=(0.0, 1.0, 1.0, 1.0),
            )

            flip_stand = sg.Mesh(
                str(STAND_STL),
                pose=SE3(0.475 + X_OFFSET, 0.2 + Y_OFFSET, TABLE_Z_OFFSET),
                scale=0.001,
                color=(0.0, 1.0, 1.0, 1.0),
            )

            checker_projection = sg.Cylinder(
                radius=0.01375, length=0.006, color=(0.5, 1, 0.5, 0.5)
            )

            # HACK: Stop the rendering thread and add custom model
            # Restarts the rendering thread afterwards
            # Your IDE may not like this, as it forcably uses private methods. Fuck your IDE, it works
            viz = self.visualizer
            viz._is_render_running = False
            viz._rtb_rendering_thread.join()
            viz.env.add_shape(board)
            viz.env.add_shape(flip_stand)
            viz.env.add_shape(checker_projection, callback=self.update_projection)

            for i in range(0, 8):
                for j in range(0, 8):
                    plate = sg.Cuboid(
                        scale=[0.039, 0.039, 0.0024],
                        pose=SE3(
                            0.3385 + X_OFFSET + i * 0.039,
                            -0.1365 + Y_OFFSET + j * 0.039,
                            0.0512 + TABLE_Z_OFFSET,
                        ),
                        color="white" if (i + j) % 2 == 0 else "black",
                    )
                    viz.env.add_shape(plate)

            viz.env.set_camera_pose([0.5, -0.5, 1], [0.475, 0, 0.05])
            viz._is_render_running = True
            viz._rtb_rendering_thread = threading.Thread(
                target=viz._RtbVisualizer__run_render_loop, daemon=True
            )
            viz._rtb_rendering_thread.start()

        self.q_current = q_start

        return

    def update_projection(self, simulation_time, _ui_values) -> SE3:
        if self.visualizer is None:
            return SE3()
        end_effector_pose = self.panda_rtb_model.fkine(self.visualizer.q)
        return SE3(
            end_effector_pose.t[0],
            end_effector_pose.t[1],
            0.0524 + TABLE_Z_OFFSET + 0.003,
        )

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
        relative_vel_factor: float = DEFAULT_VEL_FACTOR,
        relative_acc_factor: float = DEFAULT_ACC_FACTOR,
        relative_jerk_factor: float = DEFAULT_JER_FACTOR,
    ) -> None:
        """
        Takes a target point, compute the trajectory and add it to the trajectory queue

        call run_joint_trajectories to run the trajectories in the queue
        """
        print("se3_target: ", se3_target)
        motion_generator = RuckigMotionGenerator()
        if not self.q_trajs:
            q_start = self.q_current
        else:
            q_start = self.q_trajs[-1][-1]

        se3_start = self.panda_rtb_model.fkine(q_start)
        cartesian_traj = motion_generator.calculate_cartesian_pose_trajectory(
            se3_start,
            se3_target,
            relative_vel_factor,
            relative_acc_factor,
            relative_jerk_factor,
        )[0]
        q_traj = motion_generator.cartesian_pose_to_joint_trajectory(
            self.panda_rtb_model, q_start, cartesian_traj
        )
        self.q_trajs.append(q_traj)

        return

    def run_joint_trajectories(
        self, sim_prompt: bool = False, real_prompt: bool = True
    ) -> None:
        """
        run the trajectories in the trajectory queue
        prompt booleans controls whether it will ask for confirmation before execution or not
        """
        if self.visualizer:
            if sim_prompt:
                input("Press [Enter] to run the trajectories in visualizer\n")
            for q_traj in self.q_trajs:
                self.visualizer.run_joint_trajectory(q_traj, self.TRAJECTORY_TIME_DELTA)
        if self.real_robot:
            if real_prompt:
                input("Press [Enter] to run on the REAL robot\n")
            for q_traj in self.q_trajs:
                self.real_robot.run_joint_trajectory(q_traj, self.TRAJECTORY_TIME_DELTA)

        self.q_trajs.clear()
        self.q_current = self.get_current_joint_positions()
        return

    def move_gripper(
        self,
        target_width: float,
        speed: float = DEFAULT_GRIPPER_SPEED,
        sim_prompt: bool = False,
        real_prompt: bool = True,
    ) -> None:
        """
        move the gripper to the target_width with the given speed
        prompt booleans controls whether it will ask for confirmation before execution or not
        """
        if self.visualizer:
            if sim_prompt:
                input("Press [Enter] to move the gripper in visualizer\n")
            self.visualizer.move_gripper(target_width, speed)
        if self.gripper is not None:
            if real_prompt:
                input("Press [Enter] to move the gripper on the REAL robot\n")
            self.gripper.move(target_width, speed)
        return

    def reset_position(
        self,
        relative_vel_factor: float = DEFAULT_VEL_FACTOR,
        relative_acc_factor: float = DEFAULT_ACC_FACTOR,
        relative_jerk_factor: float = DEFAULT_JER_FACTOR,
        sim_prompt: bool = False,
        real_prompt: bool = True,
    ) -> None:
        """
        return to the defined defualt position (where the camera takes photo and waits for next instruction
        """
        if self.real_robot:
            self.real_robot.move_home(relative_vel_factor)
            self.q_current = self.real_robot.get_current_joint_positions()
        self.add_trajectory(
            self.se3_home,
            relative_vel_factor,
            relative_acc_factor,
            relative_jerk_factor,
        )
        self.run_joint_trajectories(sim_prompt=sim_prompt, real_prompt=real_prompt)
        return

    def move_to_coord(
        self,
        coord_str: str,
        x_offset: float = 0,
        y_offset: float = 0,
        relative_vel_factor: float = DEFAULT_VEL_FACTOR,
        relative_acc_factor: float = DEFAULT_ACC_FACTOR,
        relative_jerk_factor: float = DEFAULT_JER_FACTOR,
        sim_prompt: bool = False,
        real_prompt: bool = True,
    ) -> None:
        """
        During hover state!
        move end-effector to the given chessboard coordinate, with the given velocity,
        acceleration, and jerk factor

        caller can provide a custom offset from the coordinate

        chessboard coordinate goes from a1 to h8
        """
        pattern = re.compile(r"^[a-h][1-8]$")
        coord = coord_str.strip().lower()

        if not pattern.fullmatch(coord):
            print("Invalid coordinate input")
            return

        if coord[0] <= "d":
            se3_target = (
                SE3.Ty(0.039 * (ord(coord[0]) - ord("d")) - 0.0195)
                * self.se3_board_centre
            )
        else:
            se3_target = (
                SE3.Ty(0.039 * (ord(coord[0]) - ord("e")) + 0.0195)
                * self.se3_board_centre
            )

        if int(coord[1]) <= 4:
            se3_target = SE3.Tx(0.039 * (4 - int(coord[1])) + 0.0195) * se3_target
        else:
            se3_target = SE3.Tx(0.039 * (5 - int(coord[1])) - 0.0195) * se3_target

        se3_target = SE3.Tx(x_offset) * se3_target
        se3_target = SE3.Ty(y_offset) * se3_target

        if coord == "g4" or coord == "g5" or coord == "h4" or coord == "h5":
            se3_target = se3_target * SE3.Rz(np.pi / 2)

        self.add_trajectory(
            se3_target, relative_vel_factor, relative_acc_factor, relative_jerk_factor
        )

        self.run_joint_trajectories(sim_prompt=sim_prompt, real_prompt=real_prompt)

        return

    def gripper_open(self) -> None:
        self.move_gripper(GRIPPER_OPEN, DEFAULT_GRIPPER_SPEED, False, False)
        return

    def gripper_grasp(
        self,
        target_width: float,
        speed: float = DEFAULT_GRIPPER_SPEED,
        force: float = DEFAULT_GRIPPER_GRASP_FORCE,
        sim_prompt: bool = False,
        real_prompt: bool = True,
    ) -> bool:
        if self.visualizer:
            if sim_prompt:
                input("Press [Enter] to move the gripper in visualizer\n")
            self.visualizer.move_gripper(target_width, speed)
        if self.gripper is not None:
            if real_prompt:
                input("Press [Enter] to move the gripper on REAL robot\n")
            return self.gripper.grasp(target_width, speed, force)
        return True

    def pickup_checker_piece(self) -> None:
        if self.q_trajs:
            print("There are trajectories not finished, cannot run this")
            return

        se3_current = self.panda_rtb_model.fkine(self.q_current)
        se3_target = SE3.Tz(-HOVER_Z_OFFSET) * se3_current

        self.add_trajectory(se3_target)
        self.run_joint_trajectories(sim_prompt=False, real_prompt=False)

        self.gripper_grasp(GRIPPER_CLOSE, DEFAULT_GRIPPER_SPEED, real_prompt=False)

        se3_target = SE3.Tz(HOVER_Z_OFFSET) * se3_target

        self.add_trajectory(se3_target)
        self.run_joint_trajectories(False, False)

        return

    def release_checker_piece(self) -> None:
        if self.q_trajs:
            print("There are trajectories not finished, cannot run this")
            return

        se3_current = self.panda_rtb_model.fkine(self.q_current)
        se3_target = SE3.Tz(-HOVER_Z_OFFSET) * se3_current

        self.add_trajectory(se3_target)
        self.run_joint_trajectories(sim_prompt=False, real_prompt=False)

        self.gripper_open()

        se3_target = SE3.Tz(HOVER_Z_OFFSET) * se3_target

        self.add_trajectory(se3_target)
        self.run_joint_trajectories(False, False)
        return

    def flip_checker_piece(
        self,
        coord_str: str,
        x_offset: float = 0,
        y_offset: float = 0,
        relative_vel_factor: float = DEFAULT_VEL_FACTOR,
        relative_acc_factor: float = DEFAULT_ACC_FACTOR,
        relative_jerk_factor: float = DEFAULT_JER_FACTOR,
    ) -> None:
        """
        During hover state!! Same as `move_to_coord`!!!
        pickup a checker piece to the given chessboard coordinate with custom x and y offset

        then flip them, and put it back
        """
        pattern = re.compile(r"^[a-h][1-8]$")
        coord = coord_str.strip().lower()

        if not pattern.fullmatch(coord):
            print("Invalid coordinate input")
            return

        self.move_to_coord(
            coord,
            x_offset=x_offset,
            y_offset=y_offset,
            relative_vel_factor=relative_vel_factor,
            relative_acc_factor=relative_acc_factor,
            relative_jerk_factor=relative_jerk_factor,
            real_prompt=False,
        )
        self.pickup_checker_piece()

        se3_target = SE3.Ty(0.19) * self.se3_board_centre
        se3_target = se3_target * SE3.Rz(-np.pi / 2)
        self.add_trajectory(
            se3_target,
            relative_vel_factor=relative_vel_factor,
            relative_acc_factor=relative_acc_factor,
            relative_jerk_factor=relative_jerk_factor,
        )

        se3_target = se3_target * SE3.Ry(np.pi / 2)
        self.add_trajectory(
            se3_target,
            relative_vel_factor=relative_vel_factor,
            relative_acc_factor=relative_acc_factor,
            relative_jerk_factor=relative_jerk_factor,
        )

        se3_target = se3_target * SE3.Tx(-0.015)
        self.add_trajectory(
            se3_target,
            relative_vel_factor=relative_vel_factor,
            relative_acc_factor=relative_acc_factor,
            relative_jerk_factor=relative_jerk_factor,
        )
        self.run_joint_trajectories(sim_prompt=False, real_prompt=False)
        self.gripper_open()

        se3_target = se3_target * SE3.Ry(-np.pi / 2)
        self.add_trajectory(
            se3_target,
            relative_vel_factor=relative_vel_factor,
            relative_acc_factor=relative_acc_factor,
            relative_jerk_factor=relative_jerk_factor,
        )
        # se3_target = se3_target * SE3.Ry(-np.pi / 2)
        # self.add_trajectory(
        #     se3_target,
        #     relative_vel_factor=relative_vel_factor,
        #     relative_acc_factor=relative_acc_factor,
        #     relative_jerk_factor=relative_jerk_factor,
        # )

        # se3_target = se3_target * SE3.Tz(-0.016)
        # se3_target = se3_target * SE3.Tx(0.018)
        # self.add_trajectory(
        #     se3_target,
        #     relative_vel_factor=relative_vel_factor,
        #     relative_acc_factor=relative_acc_factor,
        #     relative_jerk_factor=relative_jerk_factor,
        # )

        se3_target = SE3.Ty(0.2) * self.se3_board_centre
        se3_target = se3_target * SE3.Rz(-np.pi / 2)
        se3_target = se3_target * SE3.Ry(-np.pi / 2)
        self.add_trajectory(
            se3_target,
            relative_vel_factor=relative_vel_factor,
            relative_acc_factor=relative_acc_factor,
            relative_jerk_factor=relative_jerk_factor,
        )
        se3_target = (
            SE3.Tz(-PICKUP_Z - HOVER_Z_OFFSET + TABLE_Z_OFFSET + 0.1) * se3_target
        )
        se3_target = SE3.Ty(0.01) * se3_target
        self.add_trajectory(
            se3_target,
            relative_vel_factor=relative_vel_factor,
            relative_acc_factor=relative_acc_factor,
            relative_jerk_factor=relative_jerk_factor,
        )

        self.run_joint_trajectories(sim_prompt=False, real_prompt=False)
        self.gripper_grasp(GRIPPER_CLOSE, DEFAULT_GRIPPER_SPEED, real_prompt=False)

        se3_target = se3_target * SE3.Tx(-0.05)
        self.add_trajectory(
            se3_target,
            relative_vel_factor=relative_vel_factor,
            relative_acc_factor=relative_acc_factor,
            relative_jerk_factor=relative_jerk_factor,
        )

        se3_target = se3_target * SE3.Ry(np.pi / 2)
        se3_target = se3_target * SE3.Rz(np.pi / 2)
        self.add_trajectory(
            se3_target,
            relative_vel_factor=relative_vel_factor,
            relative_acc_factor=relative_acc_factor,
            relative_jerk_factor=relative_jerk_factor,
        )

        self.run_joint_trajectories(sim_prompt=False, real_prompt=False)

        self.move_to_coord(
            coord,
            x_offset=x_offset,
            y_offset=y_offset,
            relative_vel_factor=relative_vel_factor,
            relative_acc_factor=relative_acc_factor,
            relative_jerk_factor=relative_jerk_factor,
            real_prompt=False,
        )
        self.release_checker_piece()

        return
