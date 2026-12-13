import matplotlib.pyplot as plt
import numpy as np

data = np.load("trajectory_log.npz")

# 1. Time vector: shape (N,) in seconds
t = data["t"]

# 2. Joint positions: shape (N, 6) in rad -> [shoulder_pan, shoulder_lift, elbow, wrist_1, wrist_2, wrist_3]
q = data["q"]

# 3. Joint velocities: shape (N, 6) in rad/s -> [shoulder_pan, shoulder_lift, elbow, wrist_1, wrist_2, wrist_3]
qd = data["qd"]

# 4. End-effector position (ft_sensor_site, world frame): shape (N, 3) in m -> [x, y, z]
ee_pos = data["ee_pos"]

# 5. End-effector linear velocity (ft_sensor_site, world frame): shape (N, 3) in m/s -> [vx, vy, vz]
ee_vel = data["ee_vel"]

# 6. Raw wrist force & torque sensors (ft_sensor_site): shape (N, 3) each -> [x, y, z]
wrist_f = data["wrist_force"]    # N
wrist_t = data["wrist_torque"]   # N*m

# 7. Gripper gravity + inertial compensated wrist force & torque: shape (N, 3) each -> [x, y, z]
wrist_f_comp = data["wrist_force_comp"]   # N
wrist_t_comp = data["wrist_torque_comp"]  # N*m

# 8. Grasp forces: shape (N,) each
grasp_af = data["grasp_act_force"]          # actuator force
grasp_cf = data["grasp_contact_force_mag"]  # contact force magnitude (N)

joint_labels = [
    "shoulder_pan",
    "shoulder_lift",
    "elbow",
    "wrist_1",
    "wrist_2",
    "wrist_3",
]
xyz_labels = ["x", "y", "z"]

fig, axes = plt.subplots(3, 2, figsize=(14, 11), sharex=True)
fig.suptitle("UR7e + Robotiq 2F-85 Trajectory & Gripper-Compensated Wrist F/T", fontsize=14)

# Top-left: Joint positions
ax = axes[0, 0]
for i, name in enumerate(joint_labels):
    ax.plot(t, q[:, i], label=name)
ax.set_ylabel("Joint Pos (rad)")
ax.set_title("Joint Positions")
ax.legend(loc="upper right", ncol=2, fontsize=8)
ax.grid(True, alpha=0.3)

# Top-right: Joint velocities
ax = axes[0, 1]
for i, name in enumerate(joint_labels):
    ax.plot(t, qd[:, i], label=name)
ax.set_ylabel("Joint Vel (rad/s)")
ax.set_title("Joint Velocities")
ax.legend(loc="upper right", ncol=2, fontsize=8)
ax.grid(True, alpha=0.3)

# Middle-left: Raw vs. Compensated Wrist Force
ax = axes[1, 0]
for i, axis_name in enumerate(xyz_labels):
    ax.plot(t, wrist_f[:, i], linestyle="--", alpha=0.65, label=f"raw F_{axis_name}")
    ax.plot(t, wrist_f_comp[:, i], label=f"comp F_{axis_name}")
ax.set_ylabel("Force (N)")
ax.set_title("Wrist Force: Raw vs. Gripper-Compensated")
ax.legend(loc="upper right", ncol=2, fontsize=7)
ax.grid(True, alpha=0.3)

# Middle-right: Raw vs. Compensated Wrist Torque
ax = axes[1, 1]
for i, axis_name in enumerate(xyz_labels):
    ax.plot(t, wrist_t[:, i], linestyle="--", alpha=0.65, label=f"raw T_{axis_name}")
    ax.plot(t, wrist_t_comp[:, i], label=f"comp T_{axis_name}")
ax.set_ylabel("Torque (N·m)")
ax.set_title("Wrist Torque: Raw vs. Gripper-Compensated")
ax.legend(loc="upper right", ncol=2, fontsize=7)
ax.grid(True, alpha=0.3)

# Bottom-left: End-effector position
ax = axes[2, 0]
for i, axis_name in enumerate(xyz_labels):
    ax.plot(t, ee_pos[:, i], label=f"pos_{axis_name}")
ax.set_xlabel("Time (s)")
ax.set_ylabel("EE Pos (m)")
ax.set_title("End-Effector Position (World)")
ax.legend(loc="upper right", fontsize=8)
ax.grid(True, alpha=0.3)

# Bottom-right: Grasp force
ax = axes[2, 1]
ax.plot(t, grasp_af, label="actuator_force")
ax.plot(t, grasp_cf, label="contact_force_mag (N)")
ax.set_xlabel("Time (s)")
ax.set_ylabel("Force")
ax.set_title("Grasp Force")
ax.legend(loc="upper right", fontsize=8)
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig("trajectory_plots_compensated.png", dpi=150)
plt.show()