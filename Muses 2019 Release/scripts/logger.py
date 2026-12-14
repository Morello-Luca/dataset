from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Any
import numpy as np

from scripts.config import SimRunConfig, resolve_project_path
from scripts.robot_loader import RobotHandle


@dataclass
class LogConfig:
    output_path: str = "experiments/trajectory_log.npz"
    record_joint_state: bool = True
    record_ee_state: bool = True
    record_wrist_ft: bool = True
    record_wrist_comp: bool = True
    record_grasp_force: bool = True


class TrajectoryLogger:
    def __init__(self, config: LogConfig | None = None) -> None:
        self.config = config or LogConfig()
        self._buffers: dict[str, list] = {"t": [], "phase": []}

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

    def record_step(self, robot: RobotHandle, phase: int = 1) -> None:
        self._buffers["t"].append(float(robot.data.time))
        self._buffers["phase"].append(int(phase))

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

    def save(self, metadata: dict[str, Any] | None = None) -> int:
        out_path = resolve_project_path(self.config.output_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        np.savez(
            out_path,
            **{k: np.asarray(v) for k, v in self._buffers.items()},
        )
        if metadata is not None:
            meta_path = out_path.with_suffix(".json")
            meta_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
        return len(self._buffers["t"])


def build_experiment_metadata(
    cfg: SimRunConfig,
    object_meta: Any | None = None,
    spawn_pos: tuple[float, float, float] | None = None,
    grasp_plan: Any | None = None,
) -> dict[str, Any]:
    meta: dict[str, Any] = {"config": cfg.to_dict()}
    if object_meta is not None:
        meta["object"] = asdict(object_meta)
    if spawn_pos is not None:
        meta["spawn_pos"] = list(spawn_pos)
    if grasp_plan is not None:
        meta["grasp_plan"] = {
            "q0": grasp_plan.q0.tolist(),
            "target_pos_world": grasp_plan.target_pos_world.tolist(),
            "clamped_offset_local": list(grasp_plan.clamped_offset_local),
            "offset_from_com_local": list(grasp_plan.offset_from_com_local),
            "ik_pos_err": grasp_plan.ik_pos_err,
            "ik_rot_err": grasp_plan.ik_rot_err,
        }
    return meta
