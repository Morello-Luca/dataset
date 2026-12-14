import numpy as np


def evaluate_trajectory(
    traj_type: str,
    t: float,
    p0: np.ndarray,
    r0: np.ndarray,
    lift_height: float = 0.20,
    lift_duration: float = 3.0,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return desired Cartesian pose & twist (p_des, r_des, v_des, w_des) in world frame."""
    p0 = np.asarray(p0, dtype=float)
    r0 = np.asarray(r0, dtype=float)

    if traj_type == "lift_and_hold":
        p_goal = p0 + np.array([0.0, 0.0, lift_height], dtype=float)
        r_des = r0.copy()
        w_des = np.zeros(3, dtype=float)
        if t >= lift_duration or lift_duration <= 0.0:
            return p_goal, r_des, np.zeros(3, dtype=float), w_des
        tau = float(np.clip(t / lift_duration, 0.0, 1.0))
        alpha = 0.5 * (1.0 - np.cos(np.pi * tau))
        alpha_dot = 0.5 * (np.pi / lift_duration) * np.sin(np.pi * tau)
        p_des = p0 + alpha * (p_goal - p0)
        v_des = alpha_dot * (p_goal - p0)
        return p_des, r_des, v_des, w_des

    raise ValueError(f"Unknown trajectory_type: {traj_type}")
