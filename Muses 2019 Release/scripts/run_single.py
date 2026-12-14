import argparse
import sys
from pathlib import Path

if __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.config import GraspConfig, ObjectConfig, SimRunConfig
from scripts.controller import run_simulation


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a single MuJoCo manipulation experiment.")
    parser.add_argument("--name", default="single_run", help="Experiment name.")
    parser.add_argument("--object", dest="object_id", default="box_004", help="Object ID (or 'none').")
    parser.add_argument(
        "--traj",
        default="lift_and_hold",
        choices=["lift_and_hold"],
    )
    parser.add_argument("--duration", type=float, default=10.0, help="Post-grasp duration (s).")
    parser.add_argument("--offset", type=float, nargs=3, default=[0.0, 0.0, 0.0], metavar=("DX", "DY", "DZ"))
    parser.add_argument("--offset-ref", default="center", choices=["center", "com"])
    parser.add_argument("--no-grasp", action="store_true", help="Skip pre-grasp IK and grasp phase.")
    parser.add_argument("--viewer", choices=["passive", "active", "none"], default="active",help="Viewer mode.",)
    parser.add_argument("--output-dir", default="experiments", help="Directory for .npz/.json outputs.")
    args = parser.parse_args()

    obj_id = None if args.object_id.lower() == "none" else args.object_id
    cfg = SimRunConfig(
        name=args.name,
        trajectory_type=args.traj,
        output_dir=args.output_dir,
        duration=args.duration,
        headless=args.viewer == "none",
        viewer_mode=args.viewer,
        obj=ObjectConfig(object_id=obj_id),
        grasp=GraspConfig(
            enabled=not args.no_grasp,
            offset=tuple(args.offset),
            offset_reference=args.offset_ref,
        ),
    )
    out_path, n_samples = run_simulation(cfg)
    print(f"[done] {cfg.name}: saved {n_samples} samples to {out_path}")


if __name__ == "__main__":
    main()
