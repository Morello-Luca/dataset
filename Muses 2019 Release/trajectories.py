import numpy as np


def evaluate_trajectory(
    traj_type: str,
    t: float,
    q0: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Returns (q_des, qd_des) in radians and rad/s for one of 3 trajectories.
    """
    if traj_type == "sinusoid":
        amp = np.array([0.35, 0.20, 0.25, 0.15, 0.0, 0.0])
        freq = 0.5
        w = 2.0 * np.pi * freq
        q_des = q0 + amp * np.sin(w * t)
        qd_des = amp * w * np.cos(w * t)
        return q_des, qd_des

    if traj_type == "harmonic":
        # Combines fundamental + second harmonic on pan/elbow for richer motion
        amp1 = np.array([0.25, 0.15, 0.20, 0.10, 0.10, 0.0])
        amp2 = np.array([0.10, 0.00, 0.08, 0.00, 0.00, 0.0])
        w1 = 2.0 * np.pi * 0.4
        w2 = 2.0 * w1
        q_des = q0 + amp1 * np.sin(w1 * t) + amp2 * np.sin(w2 * t)
        qd_des = amp1 * w1 * np.cos(w1 * t) + amp2 * w2 * np.cos(w2 * t)
        return q_des, qd_des

    if traj_type == "smooth_sweep":
        # Smooth oscillatory wrist + shoulder sweep
        amp = np.array([0.20, 0.25, 0.15, 0.25, 0.30, 0.20])
        freq = 0.35
        w = 2.0 * np.pi * freq
        q_des = q0 + amp * (1.0 - np.cos(w * t)) * 0.5
        qd_des = amp * 0.5 * w * np.sin(w * t)
        return q_des, qd_des

    raise ValueError(f"Unknown trajectory_type: {traj_type}")