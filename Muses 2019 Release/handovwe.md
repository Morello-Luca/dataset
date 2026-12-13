# UR7e + Robotiq 2F-85 MuJoCo Simulation — Summary

## Project Goals

* Run direct torque-controlled simulations of the **UR7e** arm with an attached **Robotiq 2F-85** gripper in MuJoCo ($\tau = K_p e + K_d \dot{e} + \tau_{\text{bias}}$).
* Track and record joint positions/velocities, end-effector position/linear velocity, wrist force/torque sensor readings, and grasp forces into `.npz` logs.
* Compensate wrist force/torque readings analytically for gripper gravity and linear/rotational inertial forces ($\mathbf{I}\alpha + \omega \times \mathbf{I}\omega$) to isolate external/contact forces.
* Inspect trajectories one by one with `run_trajectory.py` first to verify motion and add/save runs into headless dataset batches, then execute parallel headless runs and compare logged results.

---

## Files Overview

* **`model_setup.py`**: Builds the combined UR7e + Robotiq 2F-85 model attached at `ft_sensor_site`, sets arm actuators to direct torque control (`gainprm[0]=1.0`, `biastype=NONE`), and provides state, end-effector, grasp force, and raw/compensated wrist F/T helpers.
* **`telemetry_logger.py`**: Provides `LogConfig` and `TrajectoryLogger` to buffer step telemetry cleanly after `mj_step` and export `.npz` files without cluttering the control loop.
* **`trajectories.py`**: Defines trajectory generators (`sinusoid`, `harmonic`, `smooth_sweep`) returning `(q_des, qd_des)` at simulation time `t`.
* **`sim_config.py`**: Stores `SimRunConfig` parameters (trajectory type, output path, duration, `q0`, `kp`, `kd`, `headless`, `verbose`) and default run configurations.
* **`run_trajectory.py`**: Single-trajectory runner with viewer support for inspecting trajectories one by one and saving/adding them to the dataset before headless batching.
* **`run_parallel_sims.py`**: Runs multiple simulations concurrently in separate processes (`spawn` context) with a single-line progress bar and `.npz` logging.
* **`plot_trajectory.py`**: Loads `.npz` files (with commented signal ordering) and plots joint states, end-effector position, raw vs. compensated wrist force/torque, and grasp forces.