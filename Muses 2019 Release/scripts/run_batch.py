import argparse
import multiprocessing as mp
from multiprocessing.queues import Queue as MpQueue
import os
from pathlib import Path
import sys
import time
import numpy as np

os.environ.setdefault("OMP_NUM_THREADS", "1")

if __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.config import GraspConfig, ObjectConfig, SimRunConfig, get_default_runs
from scripts.controller import run_simulation
from scripts.object_loader import load_object_metadata


def _worker(cfg: SimRunConfig, progress_q: MpQueue | None) -> None:
    t0 = time.perf_counter()

    def _on_progress(pct: float) -> None:
        if progress_q is not None:
            progress_q.put((cfg.name, pct, False, ""))

    out_path, n_samples = run_simulation(cfg, progress_cb=_on_progress)
    elapsed = time.perf_counter() - t0
    if progress_q is not None:
        progress_q.put(
            (cfg.name, 100.0, True, f"{cfg.name}: {n_samples} samples in {elapsed:.2f}s -> {out_path.name}")
        )


def build_sampled_runs(
    object_ids: list[str],
    trajectories: list[str],
    n_offsets: int,
    seed: int,
    duration: float,
    headless: bool,
    verbose: bool,
    output_dir: str,
) -> list[SimRunConfig]:
    """Generate experiment configs with deterministic sampled (dy, dz) grasp offsets."""
    rng = np.random.default_rng(seed)
    runs: list[SimRunConfig] = []
    pad_margin = 0.012

    for obj_id in object_ids:
        meta = load_object_metadata(obj_id)
        max_y = max(0.0, meta.half_extents[1] - pad_margin)
        max_z = max(0.0, meta.half_extents[2] - pad_margin)

        for k in range(n_offsets):
            dy = float(rng.uniform(-max_y, max_y)) if n_offsets > 1 else 0.0
            dz = float(rng.uniform(-max_z, max_z)) if n_offsets > 1 else 0.0
            traj = trajectories[k % len(trajectories)]
            runs.append(
                SimRunConfig(
                    name=f"{obj_id}_g{k:02d}_{traj}",
                    trajectory_type=traj,
                    output_dir=output_dir,
                    duration=duration,
                    headless=headless,
                    verbose=verbose,
                    seed=seed + k,
                    obj=ObjectConfig(object_id=obj_id),
                    grasp=GraspConfig(
                        enabled=True,
                        offset=(0.0, dy, dz),
                        offset_reference="center",
                        pad_margin=pad_margin,
                    ),
                )
            )
    return runs


def main() -> None:
    parser = argparse.ArgumentParser(description="Run MuJoCo manipulation experiments in parallel.")
    parser.add_argument("--objects", nargs="+", default=None, help="Object IDs (e.g. box_000 box_001).")
    parser.add_argument("--n-offsets", type=int, default=1, help="Grasp offsets sampled per object.")
    parser.add_argument("--seed", type=int, default=42, help="RNG seed for grasp offset sampling.")
    parser.add_argument("--duration", type=float, default=5.0, help="Excitation duration (s).")
    parser.add_argument("--output-dir", default="experiments", help="Output directory.")
    parser.add_argument("--viewer", action="store_true", help="Launch a passive viewer per process.")
    parser.add_argument("-q", "--quiet", action="store_true", help="Suppress progress output.")
    args = parser.parse_args()

    verbose = not args.quiet
    if args.objects:
        runs = build_sampled_runs(
            object_ids=args.objects,
            trajectories=["sinusoid", "harmonic", "smooth_sweep"],
            n_offsets=args.n_offsets,
            seed=args.seed,
            duration=args.duration,
            headless=not args.viewer,
            verbose=verbose,
            output_dir=args.output_dir,
        )
    else:
        runs = get_default_runs(headless=not args.viewer, verbose=verbose)

    ctx = mp.get_context("spawn")
    progress_q: MpQueue | None = ctx.Queue() if verbose else None

    t_start = time.perf_counter()
    processes = [
        ctx.Process(target=_worker, args=(cfg, progress_q), name=cfg.name)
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

            bar_len = 16
            parts = []
            for name, pct in pcts.items():
                filled = int(bar_len * pct / 100.0)
                bar = "#" * filled + "-" * (bar_len - filled)
                parts.append(f"{name} [{bar}] {pct:5.1f}%")
            print("\r" + " | ".join(parts), end="", flush=True)
            time.sleep(0.05)

        print()
        for msg in done_msgs:
            print(f"[done] {msg}")
        print(f"[main] All {len(runs)} runs completed in {time.perf_counter() - t_start:.2f}s")
    else:
        for p in processes:
            p.join()

    failed = [p.name for p in processes if p.exitcode != 0]
    if failed:
        raise RuntimeError(f"Worker processes failed: {failed}")


if __name__ == "__main__":
    main()
