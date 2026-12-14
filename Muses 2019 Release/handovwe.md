# UR7e + Robotiq 2F-85 MuJoCo Simulation Framework

## Architecture (`scripts/`)

* **`scripts/config.py`**: Dataclasses (`SceneConfig`, `RobotConfig`, `ObjectConfig`, `GraspConfig`, `SimRunConfig`) and `get_default_runs()`.
* **`scripts/scene_builder.py`**: Stage 0 — creates the base `MjSpec` with solver/gravity options, lighting, skybox, and ground plane.
* **`scripts/robot_loader.py`**: Stage 1 — loads UR7e + Robotiq 2F-85, configures direct torque control, and provides `RobotHandle` (joint state, EE pose/vel, grasp force, and gripper-compensated wrist F/T).
* **`scripts/object_loader.py`**: Stage 2 — discovers and parses object XMLs from `Object Dataset/` and injects the selected object at deterministic coordinates without duplicating scene floor/lights.
* **`scripts/grasp_init.py`**: Stage 3 — enforces the X-axis grasp constraint, clamps `(dy, dz)` grasp offsets to feasible box faces, and solves damped least-squares IK for pre-grasp `q0`.
* **`scripts/trajectories.py`**: Trajectory generators (`sinusoid`, `harmonic`, `smooth_sweep`).
* **`scripts/controller.py`**: Shared `build_simulation()`, `step_controller()`, and `run_simulation()` (pre-grasp close phase followed by excitation trajectory).
* **`scripts/logger.py`**: Saves `.npz` telemetry (including `phase` tags) and `.json` experiment metadata/configuration.
* **`scripts/run_single.py`**: Single-experiment CLI (`--object`, `--traj`, `--offset`, `--viewer`).
* **`scripts/run_batch.py`**: Parallel batch runner (`--objects`, `--n-offsets`, `--seed`) using `multiprocessing` (`spawn`).
* **`scripts/plot_results.py`**: Telemetry plotter (`--input`, `--save`, `--no-show`).
