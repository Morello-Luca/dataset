import mujoco
import mujoco.viewer
import numpy as np

from model_setup import build_robot
from telemetry_logger import LogConfig, TrajectoryLogger

Q0 = np.array([0.0, -1.2, 1.4, -0.2, 1.5708, 0.0])
AMP = np.array([0.35, 0.20, 0.25, 0.15, 0.0, 0.0])
FREQ = 0.5  # Hz
KP = np.array([120.0, 150.0, 100.0, 40.0, 30.0, 15.0])
KD = np.array([25.0, 30.0, 20.0, 8.0, 6.0, 3.0])


def desired_trajectory(t: float) -> tuple[np.ndarray, np.ndarray]:
    omega = 2.0 * np.pi * FREQ
    q_des = Q0 + AMP * np.sin(omega * t)
    qd_des = AMP * omega * np.cos(omega * t)
    return q_des, qd_des


def main() -> None:
    robot = build_robot()
    robot.set_qpos(Q0)
    logger = TrajectoryLogger(LogConfig(output_path="trajectory_log.npz"))

    with mujoco.viewer.launch_passive(robot.model, robot.data) as viewer:
        while viewer.is_running():
            q_des, qd_des = desired_trajectory(robot.data.time)
            q_cur, qd_cur, tau_bias = robot.get_state()

            tau_cmd = KP * (q_des - q_cur) + KD * (qd_des - qd_cur) + tau_bias
            robot.apply_torques(tau_cmd)

            mujoco.mj_step(robot.model, robot.data)
            viewer.sync()

            logger.record_step(robot)

    logger.save()


if __name__ == "__main__":
    main()