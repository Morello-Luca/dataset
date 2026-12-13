from dataclasses import dataclass


@dataclass(frozen=True)
class SimRunConfig:
    name: str
    trajectory_type: str
    output_path: str
    duration: float = 5.0
    headless: bool = True
    verbose: bool = True
    q0: tuple[float, ...] = (0.0, -1.2, 1.4, -0.2, 1.5708, 0.0)
    kp: tuple[float, ...] = (120.0, 150.0, 100.0, 40.0, 30.0, 15.0)
    kd: tuple[float, ...] = (25.0, 30.0, 20.0, 8.0, 6.0, 3.0)


def get_default_runs(headless: bool = True, verbose: bool = True) -> list[SimRunConfig]:
    return [
        SimRunConfig(
            name="run_1_sinusoid",
            trajectory_type="sinusoid",
            output_path="trajectory_log_1.npz",
            duration=5.0,
            headless=headless,
            verbose=verbose,
        ),
        SimRunConfig(
            name="run_2_harmonic",
            trajectory_type="harmonic",
            output_path="trajectory_log_2.npz",
            duration=5.0,
            headless=headless,
            verbose=verbose,
        ),
        SimRunConfig(
            name="run_3_smooth_sweep",
            trajectory_type="smooth_sweep",
            output_path="trajectory_log_3.npz",
            duration=5.0,
            headless=headless,
            verbose=verbose,
        ),
    ]