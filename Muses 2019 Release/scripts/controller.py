from pathlib import Path
import time
from typing import Callable
import mujoco
import mujoco.viewer
import numpy as np

from scripts.config import SimRunConfig, resolve_project_path
from scripts.grasp_init import GraspPlan, solve_pregrasp_ik
from scripts.logger import LogConfig, TrajectoryLogger, build_experiment_metadata
from scripts.object_loader import ObjectHandle, attach_object_to_spec, bind_object_handle
from scripts.robot_loader import RobotHandle, attach_robot_to_spec, bind_robot_handle
from scripts.scene_builder import create_scene_spec
from scripts.trajectories import evaluate_trajectory


def build_simulation(
    cfg: SimRunConfig,
) -> tuple[RobotHandle, ObjectHandle | None, GraspPlan | None, tuple[float, float, float] | None]:
    """Assemble scene -> robot -> object -> pre-grasp initialization."""
    spec = create_scene_spec(cfg.scene)
    attach_robot_to_spec(spec, cfg.robot)

    obj_meta = None
    spawn_pos = None
    if cfg.obj.object_id is not None:
        obj_meta, spawn_pos = attach_object_to_spec(spec, cfg.obj)

    model = spec.compile()
    data = mujoco.MjData(model)

    robot = bind_robot_handle(model, data, cfg.robot)
    obj_handle = bind_object_handle(model, data, obj_meta) if obj_meta is not None else None

    q_seed = np.asarray(cfg.robot.q0_seed, dtype=float)
    grasp_plan = None
    if obj_meta is not None and spawn_pos is not None and cfg.grasp.enabled:
        grasp_plan = solve_pregrasp_ik(
            robot=robot,
            meta=obj_meta,
            spawn_pos=spawn_pos,
            spawn_quat=cfg.obj.spawn_quat,
            cfg=cfg.grasp,
            q_seed=q_seed,
        )
        robot.set_qpos(grasp_plan.q0)
        robot.set_gripper_ctrl(cfg.grasp.open_ctrl)
    else:
        robot.set_qpos(q_seed)

    return robot, obj_handle, grasp_plan, spawn_pos


def step_controller(
    robot: RobotHandle,
    cfg: SimRunConfig,
    q0: np.ndarray,
    grasp_phase_duration: float,
    q_lift: np.ndarray | None = None,
) -> int:
    """Execute one control + physics step; returns phase (0=grasp, 1=lift/trajectory)."""
    kp = np.asarray(cfg.robot.kp, dtype=float)
    kd = np.asarray(cfg.robot.kd, dtype=float)
    t = float(robot.data.time)

    if t < grasp_phase_duration:
        phase = 0
        q_des = q0
        qd_des = np.zeros_like(q0)
        robot.set_gripper_ctrl(cfg.grasp.close_ctrl)
    else:
        phase = 1
        q_des, qd_des = evaluate_trajectory(
            cfg.trajectory_type,
            t - grasp_phase_duration,
            q0,
            q_target=q_lift,
            lift_duration=cfg.grasp.lift_duration,
        )
        if cfg.obj.object_id is not None and cfg.grasp.enabled:
            robot.set_gripper_ctrl(cfg.grasp.close_ctrl)

    q_cur, qd_cur, tau_bias = robot.get_state()
    tau_cmd = kp * (q_des - q_cur) + kd * (qd_des - qd_cur) + tau_bias
    robot.apply_torques(tau_cmd)
    mujoco.mj_step(robot.model, robot.data)
    return phase


def run_simulation(
    cfg: SimRunConfig,
    progress_cb: Callable[[float], None] | None = None,
) -> tuple[Path, int]:
    """Run a single simulation (headless or viewer) and save telemetry + metadata."""
    robot, obj_handle, grasp_plan, spawn_pos = build_simulation(cfg)
    q0 = grasp_plan.q0 if grasp_plan is not None else np.asarray(cfg.robot.q0_seed, dtype=float)
    q_lift = grasp_plan.q_lift if grasp_plan is not None else None

    has_grasp_phase = cfg.obj.object_id is not None and cfg.grasp.enabled
    grasp_dur = cfg.grasp.settle_duration if has_grasp_phase else 0.0
    total_dur = grasp_dur + cfg.duration

    out_path = resolve_project_path(cfg.output_dir) / f"{cfg.name}.npz"
    logger = TrajectoryLogger(LogConfig(output_path=str(out_path)))

    next_report_t = 0.25
    if cfg.headless:
        while robot.data.time < total_dur:
            phase = step_controller(robot, cfg, q0, grasp_dur, q_lift=q_lift)
            logger.record_step(robot, phase=phase)
            if progress_cb is not None and robot.data.time >= next_report_t:
                progress_cb(min(100.0, 100.0 * robot.data.time / total_dur))
                next_report_t += 0.25
    else:
        dt = float(robot.model.opt.timestep)
        with mujoco.viewer.launch_passive(robot.model, robot.data) as viewer:
            while viewer.is_running() and robot.data.time < total_dur:
                step_start = time.perf_counter()
                phase = step_controller(robot, cfg, q0, grasp_dur, q_lift=q_lift)
                viewer.sync()
                logger.record_step(robot, phase=phase)
                time_until_next = dt - (time.perf_counter() - step_start)
                if time_until_next > 0:
                    time.sleep(time_until_next)

    metadata = build_experiment_metadata(
        cfg,
        object_meta=obj_handle.metadata if obj_handle is not None else None,
        spawn_pos=spawn_pos,
        grasp_plan=grasp_plan,
    )
    n_samples = logger.save(metadata=metadata)
    return out_path, n_samples
