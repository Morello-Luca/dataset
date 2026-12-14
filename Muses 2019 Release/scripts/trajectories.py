import numpy as np


def evaluate_trajectory(
    traj_type: str,
    t: float,
    q0: np.ndarray,
    q_target: np.ndarray | None = None,
    lift_duration: float = 1.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Return (q_des, qd_des) in radians and rad/s for the given trajectory type."""
    if traj_type == "lift_and_hold":
        q_goal = q0 if q_target is None else q_target
        if t >= lift_duration or lift_duration <= 0.0:
            return q_goal.copy(), np.zeros_like(q_goal)
        tau = float(np.clip(t / lift_duration, 0.0, 1.0))
        alpha = 0.5 * (1.0 - np.cos(np.pi * tau))
        alpha_dot = 0.5 * (np.pi / lift_duration) * np.sin(np.pi * tau)
        q_des = q0 + alpha * (q_goal - q0)
        qd_des = alpha_dot * (q_goal - q0)
        return q_des, qd_des
    if traj_type == "sinusoid":
        amp = np.array([0.35, 0.20, 0.25, 0.15, 0.0, 0.0])
        freq = 0.5
        w = 2.0 * np.pi * freq
        q_des = q0 + amp * np.sin(w * t)
        qd_des = amp * w * np.cos(w * t)
        return q_des, qd_des

    if traj_type == "harmonic":
        amp1 = np.array([0.25, 0.15, 0.20, 0.10, 0.10, 0.0])
        amp2 = np.array([0.10, 0.00, 0.08, 0.00, 0.00, 0.0])
        w1 = 2.0 * np.pi * 0.4
        w2 = 2.0 * w1
        q_des = q0 + amp1 * np.sin(w1 * t) + amp2 * np.sin(w2 * t)
        qd_des = amp1 * w1 * np.cos(w1 * t) + amp2 * w2 * np.cos(w2 * t)
        return q_des, qd_des

    if traj_type == "smooth_sweep":
        amp = np.array([0.20, 0.25, 0.15, 0.25, 0.30, 0.20])
        freq = 0.35
        w = 2.0 * np.pi * freq
        q_des = q0 + amp * (1.0 - np.cos(w * t)) * 0.5
        qd_des = amp * 0.5 * w * np.sin(w * t)
        return q_des, qd_des

    raise ValueError(f"Unknown trajectory_type: {traj_type}")
