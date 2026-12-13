import argparse
import multiprocessing as mp
from multiprocessing.queues import Queue as MpQueue
import os
import time

os.environ.setdefault("OMP_NUM_THREADS", "1")

import mujoco
import mujoco.viewer
import numpy as np

from model_setup import build_robot
from sim_config import SimRunConfig, get_default_runs
from telemetry_logger import LogConfig, TrajectoryLogger
from trajectories import evaluate_trajectory


def _step_controller(robot, cfg: SimRunConfig) -> None:
    q0 = np.asarray(cfg.q0, dtype=float)
    kp = np.asarray(cfg.kp, dtype=float)
    kd = np.asarray(cfg.kd, dtype=float)

    q_des, qd_des = evaluate_trajectory(cfg.trajectory_type, robot.data.time, q0)
    q_cur, qd_cur, tau_bias = robot.get_state()

    tau_cmd = kp * (q_des - q_cur) + kd * (qd_des - qd_cur) + tau_bias
    robot.apply_torques(tau_cmd)
    mujoco.mj_step(robot.model, robot.data)


def run_single_sim(cfg: SimRunConfig, progress_q: MpQueue | None = None) -> None:
    t0 = time.perf_counter()
    robot = build_robot()
    q0 = np.asarray(cfg.q0, dtype=float)
    robot.set_qpos(q0)

    logger = TrajectoryLogger(LogConfig(output_path=cfg.output_path))
    steps = 0
    next_report_t = 0.25

    if cfg.headless:
        while robot.data.time < cfg.duration:
            _step_controller(robot, cfg)
            logger.record_step(robot)
            steps += 1
            if progress_q is not None and robot.data.time >= next_report_t:
                pct = min(100.0, 100.0 * robot.data.time / cfg.duration)
                progress_q.put((cfg.name, pct, False, ""))
                next_report_t += 0.25
    else:
        with mujoco.viewer.launch_passive(robot.model, robot.data) as viewer:
            while viewer.is_running() and robot.data.time < cfg.duration:
                _step_controller(robot, cfg)
                viewer.sync()
                logger.record_step(robot)
                steps += 1

    n_samples = logger.save()
    elapsed = time.perf_counter() - t0
    if progress_q is not None:
        progress_q.put(
            (cfg.name, 100.0, True, f"{cfg.name}: {n_samples} samples in {elapsed:.2f}s")
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Run 3 MuJoCo trajectories in parallel.")
    parser.add_argument("--viewer", action="store_true", help="Launch a passive viewer per process.")
    parser.add_argument("-q", "--quiet", action="store_true", help="Suppress progress output.")
    args = parser.parse_args()

    verbose = not args.quiet
    runs = get_default_runs(headless=not args.viewer, verbose=verbose)
    ctx = mp.get_context("spawn")
    progress_q: MpQueue | None = ctx.Queue() if verbose else None

    t_start = time.perf_counter()
    processes = [
        ctx.Process(target=run_single_sim, args=(cfg, progress_q), name=cfg.name)
        for cfg in runs
    ]
    for p in processes:
        p.start()

    pcts = {cfg.name: 0.0 for cfg in runs}
    done_msgs: list[str] = []

    if verbose and progress_q is not None:
        while any(p.is_alive() for p in processes) or not progress_q.empty():
            while not progress_q.empty():
                name, pct, is_done, msg = progress_q.get_nowait()
                pcts[name] = pct
                if is_done and msg:
                    done_msgs.append(msg)

            bar_len = 20
            parts = []
            for name, pct in pcts.items():
                filled = int(bar_len * pct / 100.0)
                bar = "#" * filled + "-" * (bar_len - filled)
                short_name = name.split("_", 2)[-1]
                parts.append(f"{short_name} [{bar}] {pct:5.1f}%")
            print("\r" + " | ".join(parts), end="", flush=True)
            time.sleep(0.05)

        print()  # move to next line after progress bar finishes
        for msg in done_msgs:
            print(f"[done] {msg}")
        print(f"[main] All {len(runs)} runs completed in {time.perf_counter() - t_start:.2f}s")
    else:
        for p in processes:
            p.join()


if __name__ == "__main__":
    main()