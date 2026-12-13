from dataclasses import dataclass, field
import numpy as np

from model_setup import RobotHandle


@dataclass
class LogConfig:
    output_path: str = "trajectory_log.npz"
    record_joint_state: bool = True
    record_ee_state: bool = True
    record_wrist_ft: bool = True
    record_wrist_comp: bool = True
    record_grasp_force: bool = True


class TrajectoryLogger:
    def __init__(self, config: LogConfig | None = None) -> None:
        self.config = config or LogConfig()
        self._buffers: dict[str, list] = {"t": []}

        if self.config.record_joint_state:
            self._buffers["q"] = []
            self._buffers["qd"] = []
        if self.config.record_ee_state:
            self._buffers["ee_pos"] = []
            self._buffers["ee_vel"] = []
        if self.config.record_wrist_ft:
            self._buffers["wrist_force"] = []
            self._buffers["wrist_torque"] = []
        if self.config.record_wrist_comp:
            self._buffers["wrist_force_comp"] = []
            self._buffers["wrist_torque_comp"] = []
        if self.config.record_grasp_force:
            self._buffers["grasp_act_force"] = []
            self._buffers["grasp_contact_force_mag"] = []

    def record_step(self, robot: RobotHandle) -> None:
        self._buffers["t"].append(float(robot.data.time))

        if self.config.record_joint_state:
            q_cur, qd_cur, _ = robot.get_state()
            self._buffers["q"].append(q_cur)
            self._buffers["qd"].append(qd_cur)

        if self.config.record_ee_state:
            ee_pos, ee_vel = robot.get_ee_pose_vel()
            self._buffers["ee_pos"].append(ee_pos)
            self._buffers["ee_vel"].append(ee_vel)

        if self.config.record_wrist_ft or self.config.record_wrist_comp:
            raw_f, raw_t, comp_f, comp_t = robot.get_compensated_wrist_ft()
            if self.config.record_wrist_ft:
                self._buffers["wrist_force"].append(raw_f)
                self._buffers["wrist_torque"].append(raw_t)
            if self.config.record_wrist_comp:
                self._buffers["wrist_force_comp"].append(comp_f)
                self._buffers["wrist_torque_comp"].append(comp_t)

        if self.config.record_grasp_force:
            grasp_act_f, grasp_con_f = robot.get_grasp_force()
            self._buffers["grasp_act_force"].append(grasp_act_f)
            self._buffers["grasp_contact_force_mag"].append(grasp_con_f)

    def save(self) -> int:
        np.savez(
            self.config.output_path,
            **{k: np.asarray(v) for k, v in self._buffers.items()},
        )
        n_samples = len(self._buffers["t"])
        print(f"Saved {n_samples} samples to {self.config.output_path}")
        return n_samples