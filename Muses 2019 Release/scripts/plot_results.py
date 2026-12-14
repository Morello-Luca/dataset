import argparse
from pathlib import Path
import sys
import matplotlib.pyplot as plt
import numpy as np

if __package__ is None:
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scripts.config import resolve_project_path


def plot_experiment(npz_path: Path, save_path: Path | None = None, show: bool = True) -> None:
    data = np.load(npz_path)

    t = data["t"]
    q = data["q"]
    qd = data["qd"]
    ee_pos = data["ee_pos"]
    wrist_f = data["wrist_force"]
    wrist_t = data["wrist_torque"]
    wrist_f_comp = data["wrist_force_comp"]
    wrist_t_comp = data["wrist_torque_comp"]
    grasp_af = data["grasp_act_force"]
    grasp_cf = data["grasp_contact_force_mag"]

    joint_labels = ["shoulder_pan", "shoulder_lift", "elbow", "wrist_1", "wrist_2", "wrist_3"]
    xyz_labels = ["x", "y", "z"]

    fig, axes = plt.subplots(3, 2, figsize=(14, 11), sharex=True)
    fig.suptitle(f"Experiment: {npz_path.stem}", fontsize=14)

    ax = axes[0, 0]
    for i, name in enumerate(joint_labels):
        ax.plot(t, q[:, i], label=name)
    ax.set_ylabel("Joint Pos (rad)")
    ax.set_title("Joint Positions")
    ax.legend(loc="upper right", ncol=2, fontsize=8)
    ax.grid(True, alpha=0.3)

    ax = axes[0, 1]
    for i, name in enumerate(joint_labels):
        ax.plot(t, qd[:, i], label=name)
    ax.set_ylabel("Joint Vel (rad/s)")
    ax.set_title("Joint Velocities")
    ax.legend(loc="upper right", ncol=2, fontsize=8)
    ax.grid(True, alpha=0.3)

    ax = axes[1, 0]
    for i, axis_name in enumerate(xyz_labels):
        ax.plot(t, wrist_f[:, i], linestyle="--", alpha=0.65, label=f"raw F_{axis_name}")
        ax.plot(t, wrist_f_comp[:, i], label=f"comp F_{axis_name}")
    ax.set_ylabel("Force (N)")
    ax.set_title("Wrist Force: Raw vs. Gripper-Compensated")
    ax.legend(loc="upper right", ncol=2, fontsize=7)
    ax.grid(True, alpha=0.3)

    ax = axes[1, 1]
    for i, axis_name in enumerate(xyz_labels):
        ax.plot(t, wrist_t[:, i], linestyle="--", alpha=0.65, label=f"raw T_{axis_name}")
        ax.plot(t, wrist_t_comp[:, i], label=f"comp T_{axis_name}")
    ax.set_ylabel("Torque (N·m)")
    ax.set_title("Wrist Torque: Raw vs. Gripper-Compensated")
    ax.legend(loc="upper right", ncol=2, fontsize=7)
    ax.grid(True, alpha=0.3)

    ax = axes[2, 0]
    for i, axis_name in enumerate(xyz_labels):
        ax.plot(t, ee_pos[:, i], label=f"pos_{axis_name}")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("EE Pos (m)")
    ax.set_title("End-Effector Position (World)")
    ax.legend(loc="upper right", fontsize=8)
    ax.grid(True, alpha=0.3)

    ax = axes[2, 1]
    ax.plot(t, grasp_af, label="actuator_force")
    ax.plot(t, grasp_cf, label="contact_force_mag (N)")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Force")
    ax.set_title("Grasp Force")
    ax.legend(loc="upper right", fontsize=8)
    ax.grid(True, alpha=0.3)

    plt.tight_layout()
    out_img = save_path or npz_path.with_suffix(".png")
    plt.savefig(out_img, dpi=150)
    print(f"Saved plot to {out_img}")
    if show:
        plt.show()
    else:
        plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="Plot MuJoCo experiment telemetry.")
    parser.add_argument("--input", default="experiments/single_run.npz", help="Path to .npz file.")
    parser.add_argument("--save", default=None, help="Optional output .png path.")
    parser.add_argument("--no-show", action="store_true", help="Save plot without opening window.")
    args = parser.parse_args()

    npz_path = resolve_project_path(args.input)
    save_path = resolve_project_path(args.save) if args.save else None
    plot_experiment(npz_path, save_path=save_path, show=not args.no_show)


if __name__ == "__main__":
    main()
