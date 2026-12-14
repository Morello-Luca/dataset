from dataclasses import dataclass
import mujoco
import numpy as np

from scripts.config import GraspConfig
from scripts.object_loader import ObjectMetadata
from scripts.robot_loader import RobotHandle


@dataclass(frozen=True)
class GraspPlan:
    q0: np.ndarray
    q_lift: np.ndarray
    target_pos_world: np.ndarray
    target_rot_world: np.ndarray
    clamped_offset_local: tuple[float, float, float]
    offset_from_com_local: tuple[float, float, float]
    ik_pos_err: float
    ik_rot_err: float


def compute_feasible_grasp_target(
    meta: ObjectMetadata,
    spawn_pos: tuple[float, float, float],
    spawn_quat: tuple[float, float, float, float],
    cfg: GraspConfig,
) -> tuple[np.ndarray, np.ndarray, tuple[float, float, float], tuple[float, float, float]]:
    """Compute world grasp pose respecting the object's X-axis grasp constraint."""
    rot_flat = np.zeros(9)
    mujoco.mju_quat2Mat(rot_flat, np.asarray(spawn_quat, dtype=float))
    r_obj = rot_flat.reshape(3, 3)

    ref_local = (
        np.asarray(meta.com_local, dtype=float)
        if cfg.offset_reference == "com"
        else np.zeros(3, dtype=float)
    )
    desired_local = ref_local + np.asarray(cfg.offset, dtype=float)

    hx, hy, hz = meta.half_extents
    max_y = max(0.0, hy - cfg.pad_margin)
    max_z = max(0.0, hz - cfg.pad_margin)
    # For top-down grasps, keep pinch within 0.035 m of the top face so the object
    # does not compenetrate the gripper palm/links at t = 0.
    min_z = max(-max_z, hz - 0.035) if cfg.approach == "top" else -max_z
    min_z = min(min_z, max_z)

    # Objects are only graspable along X -> keep X centered so fingers straddle [-hx, +hx]
    clamped_local = np.array(
        [
            0.0,
            float(np.clip(desired_local[1], -max_y, max_y)),
            float(np.clip(desired_local[2], min_z, max_z)),
        ],
        dtype=float,
    )

    p_world = np.asarray(spawn_pos, dtype=float) + r_obj @ clamped_local
    # Keep gripper pads clear of the floor plane (z = 0)
    p_world[2] = max(p_world[2], 0.03)

    # Align gripper closing axis (local Y) with object grasp axis (local X)
    y_grip = r_obj[:, 0].copy()
    y_grip /= np.linalg.norm(y_grip)

    if cfg.approach == "top":
        z_pref = np.array([0.0, 0.0, -1.0])
    else:
        z_pref = np.array([1.0, 0.0, 0.0])

    # Orthonormalize gripper frame
    z_grip = z_pref - np.dot(z_pref, y_grip) * y_grip
    if np.linalg.norm(z_grip) < 1e-6:
        z_grip = np.array([0.0, 1.0, 0.0])
    z_grip /= np.linalg.norm(z_grip)
    x_grip = np.cross(y_grip, z_grip)
    x_grip /= np.linalg.norm(x_grip)
    r_target = np.column_stack([x_grip, y_grip, z_grip])

    offset_from_com = clamped_local - np.asarray(meta.com_local, dtype=float)
    return (
        p_world,
        r_target,
        (float(clamped_local[0]), float(clamped_local[1]), float(clamped_local[2])),
        (float(offset_from_com[0]), float(offset_from_com[1]), float(offset_from_com[2])),
    )


def solve_ik_pose(
    robot: RobotHandle,
    target_pos: np.ndarray,
    target_rot: np.ndarray,
    q_seed: np.ndarray,
    max_iters: int = 200,
    damping: float = 0.05,
) -> tuple[np.ndarray, float, float]:
    """Solve damped least-squares IK for gripper-pinch to reach (target_pos, target_rot)."""
    q = np.asarray(q_seed, dtype=float).copy()
    robot.set_qpos(q)

    jacp = np.zeros((3, robot.model.nv))
    jacr = np.zeros((3, robot.model.nv))
    pos_err = np.inf
    rot_err = np.inf

    for _ in range(max_iters):
        cur_pos = robot.data.site_xpos[robot.pinch_site_id].copy()
        cur_rot = robot.data.site_xmat[robot.pinch_site_id].reshape(3, 3)

        e_pos = target_pos - cur_pos
        e_rot = 0.5 * (
            np.cross(cur_rot[:, 0], target_rot[:, 0])
            + np.cross(cur_rot[:, 1], target_rot[:, 1])
            + np.cross(cur_rot[:, 2], target_rot[:, 2])
        )
        pos_err = float(np.linalg.norm(e_pos))
        rot_err = float(np.linalg.norm(e_rot))
        if pos_err < 1e-4 and rot_err < 1e-3:
            break

        mujoco.mj_jacSite(robot.model, robot.data, jacp, jacr, robot.pinch_site_id)
        j_full = np.vstack([jacp[:, robot.qvel_adrs], jacr[:, robot.qvel_adrs]])
        err = np.concatenate([e_pos, e_rot])

        dq = j_full.T @ np.linalg.solve(
            j_full @ j_full.T + (damping**2) * np.eye(6), err
        )
        step_norm = np.linalg.norm(dq)
        if step_norm > 0.2:
            dq *= 0.2 / step_norm

        q = q + dq
        robot.set_qpos(q)

    return q, pos_err, rot_err


def solve_pregrasp_ik(
    robot: RobotHandle,
    meta: ObjectMetadata,
    spawn_pos: tuple[float, float, float],
    spawn_quat: tuple[float, float, float, float],
    cfg: GraspConfig,
    q_seed: np.ndarray,
    max_iters: int = 200,
    damping: float = 0.05,
) -> GraspPlan:
    """Solve IK for pre-grasp q0 and lifted hold pose q_lift."""
    target_pos, target_rot, clamped_local, offset_com = compute_feasible_grasp_target(
        meta, spawn_pos, spawn_quat, cfg
    )

    q0, pos_err, rot_err = solve_ik_pose(
        robot, target_pos, target_rot, q_seed, max_iters=max_iters, damping=damping
    )
    lift_pos = target_pos + np.array([0.0, 0.0, cfg.lift_height], dtype=float)
    q_lift, _, _ = solve_ik_pose(
        robot, lift_pos, target_rot, q0, max_iters=max_iters, damping=damping
    )
    robot.set_qpos(q0)

    return GraspPlan(
        q0=q0,
        q_lift=q_lift,
        target_pos_world=target_pos,
        target_rot_world=target_rot,
        clamped_offset_local=clamped_local,
        offset_from_com_local=offset_com,
        ik_pos_err=pos_err,
        ik_rot_err=rot_err,
    )
