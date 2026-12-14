# MuJoCo UR7e + Robotiq 2F-85 Manipulation Simulation Framework

This document describes the complete structure, architecture, file responsibilities, simulation pipeline, and experiment data formats of `Muses 2019 Release/`. It is written so that any engineer or LLM can immediately understand how the project is organized and how its components interact.

---

## 1. Directory Structure

```text
Muses 2019 Release/
├── PROJECT_OVERVIEW.md         # This comprehensive architecture & schema guide
├── handovwe.md                 # Short summary of scripts/ modules
├── ur5e/                       # UR7e / UR5e MuJoCo XMLs and .obj meshes
│   ├── ur7e.xml                # 6-DOF UR7e arm, ft_sensor_site, wrist_force & wrist_torque sensors
│   ├── scene.xml               # Standalone UR7e scene reference (not directly loaded by scripts/)
│   └── assets/                 # Visual/collision meshes
├── robotiq_2f85/               # Robotiq 2F-85 gripper MuJoCo XML and .stl meshes
│   ├── 2f85.xml                # Gripper model: fingers close along local Y, pinch site at z=0.145
│   └── assets/                 # Gripper STL meshes
├── Object Dataset/             # Centralized object database (box_000.xml .. box_012.xml)
│   └── box_XXX.xml             # Standalone box XMLs with freejoint, off-center CoM, rotated inertia
├── mujoco_menagerie/           # Upstream MuJoCo Menagerie reference models
├── scripts/                    # Modular Python simulation framework
│   ├── __init__.py
│   ├── config.py               # Frozen configuration dataclasses & default run builders
│   ├── scene_builder.py        # Stage 0: Scene, ground plane, lighting, solver & friction options
│   ├── robot_loader.py         # Stage 1: UR7e + 2F-85 attachment, direct torque mode, RobotHandle
│   ├── object_loader.py        # Stage 2: Object XML parsing & deterministic MjSpec injection
│   ├── grasp_init.py           # Stage 3: X-axis grasp constraint, offset clamping, Jacobian IK
│   ├── trajectories.py         # Trajectory generators (lift_and_hold, sinusoid, harmonic, smooth_sweep)
│   ├── controller.py           # Simulation builder, PD+bias step controller, headless/viewer runner
│   ├── logger.py               # TelemetryLogger (.npz) & metadata builder (.json)
│   ├── run_single.py           # CLI for running a single experiment (headless or passive viewer)
│   ├── run_batch.py            # CLI for parallel multi-process runs & grasp-offset sampling
│   └── plot_results.py         # CLI for plotting .npz telemetry logs
└── experiments/                # Output directory for saved simulation runs (.npz, .json, .png)
```

---

## 2. Simulation Composition & Data Flow

Every simulation is built from scratch into an independent `mujoco.MjSpec` $\rightarrow$ `MjModel` $\rightarrow$ `MjData` instance, making parallel execution across processes completely isolated (no shared global state).

```text
SimRunConfig (config.py)
  │
  ├─► Stage 0: create_scene_spec()        [scene_builder.py]  -> floor, lights, skybox, timestep, elliptic cone
  ├─► Stage 1: attach_robot_to_spec()     [robot_loader.py]   -> UR7e + 2F-85 at ft_sensor_site, direct torque actuators
  ├─► Stage 2: attach_object_to_spec()    [object_loader.py]  -> parses Object Dataset/<id>.xml, injects body + freejoint
  │
  ▼
spec.compile() -> MjModel, MjData
  │
  ├─► bind_robot_handle() / bind_object_handle()
  ├─► Stage 3: solve_pregrasp_ik()        [grasp_init.py]     -> solves q0 (pre-grasp) & q_lift (lifted pose)
  │
  ▼
run_simulation()                          [controller.py]
  ├─► Phase 0 (t < settle_duration):      Hold q0, close gripper (ctrl = 255)
  ├─► Phase 1 (t >= settle_duration):     Execute trajectory (default: lift_and_hold)
  └─► TrajectoryLogger.save()             [logger.py]         -> experiments/<name>.npz + experiments/<name>.json
```

---

## 3. Module-by-Module Reference (`scripts/`)

### `scripts/config.py`
Defines `PROJECT_ROOT`, `resolve_project_path()`, and immutable (`frozen=True`) configuration dataclasses:
- `SceneConfig`: `timestep=0.002`, `gravity=(0, 0, -9.81)`, `integrator="implicitfast"`, `cone="elliptic"`, `impratio=10.0`, `add_ground=True`, `add_skybox=True`.
- `RobotConfig`: XML paths (`ur5e/ur7e.xml`, `robotiq_2f85/2f85.xml`), `site_name="ft_sensor_site"`, `gripper_prefix="gripper-"`, `q0_seed`, and PD gains `kp`, `kd`.
- `ObjectConfig`: `object_id` (e.g. `"box_000"`, or `None` for robot-only runs), `dataset_dir="Object Dataset"`, `spawn_xy=(0.45, 0.0)`, `spawn_z=None` (`None` automatically sets `z = half_extents[2]` so the box rests flush on `z=0`), `spawn_quat=(1, 0, 0, 0)`.
- `GraspConfig`: `enabled=True`, `offset=(0, 0, 0)`, `offset_reference="center"` (`"center"` or `"com"`), `approach="top"`, `open_ctrl=0.0`, `close_ctrl=255.0`, `settle_duration=0.4`, `lift_height=0.20`, `lift_duration=1.0`, `pad_margin=0.012`.
- `SimRunConfig`: Top-level experiment config (`name`, `trajectory_type="lift_and_hold"`, `output_dir="experiments"`, `duration=3.0`, `headless`, `verbose`, `seed`, plus nested `scene`, `robot`, `obj`, `grasp`). Provides `to_dict()` for JSON export.

### `scripts/scene_builder.py`
- `create_scene_spec(cfg: SceneConfig) -> mujoco.MjSpec`: Creates the world environment (physics options, elliptic friction cone, `impratio=10`, skybox gradient, checker `groundplane` floor at `z=0`, and directional/ambient lights) independently of any robot or object.

### `scripts/robot_loader.py`
- `attach_robot_to_spec(spec, cfg)`: Loads `ur7e.xml` and `2f85.xml`, attaches the gripper at `ft_sensor_site` with prefix `gripper-`, converts the 6 arm actuators to direct torque control (`mjGAIN_FIXED`, `mjBIAS_NONE`, `gainprm[0]=1.0`, `ctrlrange=forcerange`), and attaches the arm at `(0, 0, 0)` on `spec.worldbody`.
- `bind_robot_handle(model, data, cfg) -> RobotHandle`: Binds joint/actuator/sensor/gripper indices.
- `RobotHandle`: Provides:
  - `get_state()` $\rightarrow$ `(q, qd, qfrc_bias)`
  - `set_qpos(q)` / `apply_torques(tau)` / `set_gripper_ctrl(val)`
  - `get_ee_pose_vel()` $\rightarrow$ `(ee_pos, ee_lin_vel)` at `ft_sensor_site`
  - `get_wrist_ft()` $\rightarrow$ raw `(force, torque)` in sensor frame
  - `get_compensated_wrist_ft()` $\rightarrow$ `(raw_f, raw_t, comp_f, comp_t)` subtracting gripper gravity + linear/rotational inertial forces ($\mathbf{I}\alpha + \omega \times \mathbf{I}\omega$)
  - `get_grasp_force()` $\rightarrow$ `(gripper_actuator_force, total_gripper_contact_force_magnitude)`

### `scripts/object_loader.py`
- `list_available_objects()`: Lists sorted `*.xml` stems in `Object Dataset/`.
- `load_object_metadata(object_id)`: Parses the object XML via `xml.etree.ElementTree` into `ObjectMetadata` (`half_extents`, `mass`, `com_local`, `diaginertia`, `inertia_euler`, `rgba`, `friction`).
- `attach_object_to_spec(spec, cfg)`: Injects only the object `<body>`, `<freejoint>`, `<inertial>`, and `<geom type="box">` into `spec.worldbody` at deterministic `spawn_pos` / `spawn_quat` (ignoring the standalone `<floor>`, `<light>`, and `<option>` in the raw object XMLs).
- `ObjectHandle`: Runtime wrapper with `get_pose()`, `get_com_world()`, and `set_pose()`.

### `scripts/grasp_init.py`
- **Geometric Constraint**: Objects in `Object Dataset/` have X half-extents of `0.010–0.041 m` (fitting the 2F-85's `85 mm` stroke), while Y and Z vary freely. Therefore, objects can only be grasped along their local **X** axis.
- `compute_feasible_grasp_target()`:
  1. Computes `ref_local + offset` (relative to box center or `com_local`).
  2. Keeps X centered (`0.0`) so fingers straddle `[-hx, +hx]` symmetrically.
  3. Clamps Y and Z to `[-half_extent + pad_margin, +half_extent - pad_margin]` and clamps world `z >= 0.03 m` to avoid floor collisions.
  4. Aligns the gripper's closing axis (local **Y**) with the object's local **X** axis, with gripper **Z** pointing downward (`approach="top"`).
- `solve_ik_pose()` & `solve_pregrasp_ik()`: Uses damped least-squares Jacobian IK on `gripper-pinch` to solve `q0` (pre-grasp pose) and `q_lift` (`target_pos + [0, 0, lift_height]` with the same orientation, seeded from `q0`). Returns `GraspPlan`.

### `scripts/trajectories.py`
- `evaluate_trajectory(traj_type, t, q0, q_target=None, lift_duration=1.0)`:
  - `"lift_and_hold"` (default): Smooth cosine ramp from `q0` to `q_target` (`q_lift`) over `lift_duration`, then holds `q_target` steady (`qd_des = 0`).
  - `"sinusoid"`, `"harmonic"`, `"smooth_sweep"`: Optional excitation trajectories around `q0`.

### `scripts/controller.py`
- `build_simulation(cfg)`: Executes Stages 0–3, sets `q0`, and keeps gripper open (`open_ctrl=0.0`).
- `step_controller(robot, cfg, q0, grasp_phase_duration, q_lift)`: Runs PD + gravity/Coriolis compensation ($\tau = K_p(q_{\text{des}} - q) + K_d(\dot{q}_{\text{des}} - \dot{q}) + \tau_{\text{bias}}$) and steps `mj_step`.
  - `t < settle_duration`: `phase = 0` (holds `q0`, closes gripper with `close_ctrl=255.0`).
  - `t >= settle_duration`: `phase = 1` (evaluates `trajectory_type` starting at `t - settle_duration`).
- `run_simulation(cfg, progress_cb=None)`: Runs headless or real-time-paced passive viewer (`mujoco.viewer.launch_passive`) and saves `.npz` + `.json` outputs.

### `scripts/logger.py`
- `TrajectoryLogger`: Buffers step-by-step telemetry and saves `.npz` + optional `.json` metadata.
- `build_experiment_metadata()`: Packages `config`, `object`, `spawn_pos`, and `grasp_plan` into a JSON-serializable dict.

### Entrypoints
- `scripts/run_single.py`: Single-run CLI (`--name`, `--object`, `--traj`, `--duration`, `--offset DX DY DZ`, `--offset-ref`, `--no-grasp`, `--viewer`, `--output-dir`).
- `scripts/run_batch.py`: Parallel `multiprocessing` (`spawn`) runner. Supports `--objects`, `--n-offsets` (uniformly samples `(dy, dz)` within feasible box face bounds), `--seed`, `--duration`, `--viewer`, `-q`.
- `scripts/plot_results.py`: Plots joint positions/velocities, raw vs. compensated wrist F/T, EE position, and grasp forces from any `.npz` (`--input`, `--save`, `--no-show`).

---

## 4. The `experiments/` Folder & Saved Formats

Each simulation run `<name>` writes two files into `experiments/` (plus an optional `.png` when plotted):

### 1) Telemetry Array Archive: `experiments/<name>.npz`
Loaded via `np.load("experiments/<name>.npz")`. All arrays have length $N$ along axis 0 (one sample per `0.002 s` timestep):

| Key | Shape | Units / Meaning |
| :--- | :--- | :--- |
| `t` | `(N,)` | Simulation time (s) |
| `phase` | `(N,)` | `0` = grasp closing/settling phase, `1` = post-grasp trajectory/lift/hold phase |
| `q` | `(N, 6)` | Arm joint positions (rad): `[shoulder_pan, shoulder_lift, elbow, wrist_1, wrist_2, wrist_3]` |
| `qd` | `(N, 6)` | Arm joint velocities (rad/s) |
| `ee_pos` | `(N, 3)` | `ft_sensor_site` world position (m) |
| `ee_vel` | `(N, 3)` | `ft_sensor_site` world linear velocity (m/s) |
| `wrist_force` | `(N, 3)` | Raw wrist force sensor reading in sensor frame (N) |
| `wrist_torque` | `(N, 3)` | Raw wrist torque sensor reading in sensor frame (N·m) |
| `wrist_force_comp` | `(N, 3)` | Gripper-compensated wrist force in sensor frame (N) |
| `wrist_torque_comp` | `(N, 3)` | Gripper-compensated wrist torque in sensor frame (N·m) |
| `grasp_act_force` | `(N,)` | Gripper actuator force (`gripper-fingers_actuator`) |
| `grasp_contact_force_mag` | `(N,)` | Magnitude of summed contact forces on gripper bodies (N) |

### 2) Experiment Metadata: `experiments/<name>.json`
A self-contained JSON record enabling exact reproduction and parametric system-identification ground truth:
- `"config"`: Full serialized `SimRunConfig` (`name`, `trajectory_type`, `duration`, `seed`, `scene`, `robot`, `obj`, `grasp`).
- `"object"`: Ground-truth inertial and geometric properties parsed from `Object Dataset/<object_id>.xml` (`half_extents`, `mass`, `com_local`, `diaginertia`, `inertia_euler`, `rgba`, `friction`).
- `"spawn_pos"`: Deterministic `[x, y, z]` world spawn coordinates of the object body origin.
- `"grasp_plan"`:
  - `"q0"`: Solved 6-DOF pre-grasp joint configuration (rad).
  - `"target_pos_world"`: World `[x, y, z]` target for `gripper-pinch`.
  - `"clamped_offset_local"`: Actual `[dx, dy, dz]` grasp offset in the object's geometric frame after X-centering and face-bound clamping.
  - `"offset_from_com_local"`: Actual `[dx, dy, dz]` grasp offset relative to the object's true center of mass (`clamped_offset_local - com_local`).
  - `"ik_pos_err"` / `"ik_rot_err"`: Final IK position (m) and orientation (rad) residuals.

---

## 5. Common Commands

Run from `Muses 2019 Release/` using the Python environment with MuJoCo installed (`C:\Users\morel\anaconda3\python.exe`):

```powershell
# Single run with passive 3D viewer (lift_and_hold default)
python scripts\run_single.py --object box_000 --duration 4.0 --viewer

# Single headless run with a custom grasp offset (dx, dy, dz in meters)
python scripts\run_single.py --name box0_offset --object box_003 --offset 0 0.02 -0.02 --duration 3.0

# Parallel batch with sampled grasp offsets across multiple objects
python scripts\run_batch.py --objects box_000 box_001 box_002 --n-offsets 3 --seed 42 --duration 3.0

# Plot saved telemetry
python scripts\plot_results.py --input experiments\box0_offset.npz --no-show
```
