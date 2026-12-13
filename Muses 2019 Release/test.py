import mujoco
import mujoco.viewer

import numpy as np

arm = mujoco.MjSpec.from_file("ur5e/ur7e.xml")
gripper = mujoco.MjSpec.from_file("robotiq_2f85/2f85.xml")

site = arm.site("ft_sensor_site")
arm.attach(gripper, prefix="gripper-", suffix="", site=site)


# ==================================================================
# Switch arm actuators to direct torque control: force = 1.0 * ctrl
# ==================================================================

for act in arm.actuators:
    if act.name.startswith("gripper-"):
        continue
    act.gaintype = mujoco.mjtGain.mjGAIN_FIXED
    act.biastype = mujoco.mjtBias.mjBIAS_NONE
    act.gainprm[:] = 0.0
    act.gainprm[0] = 1.0
    act.biasprm[:] = 0.0
    act.ctrlrange = act.forcerange

model = arm.compile()
data = mujoco.MjData(model)

arm_joints = ["shoulder_pan_joint","shoulder_lift_joint","elbow_joint","wrist_1_joint","wrist_2_joint","wrist_3_joint"]
arm_actuators = ["shoulder_pan","shoulder_lift","elbow","wrist_1","wrist_2","wrist_3",]








q_ids = [mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, j) for j in arm_joints]
qpos_adrs = [model.jnt_qposadr[j] for j in q_ids]
qvel_adrs = [model.jnt_dofadr[j] for j in q_ids]
act_ids = [mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_ACTUATOR, a) for a in arm_actuators]

# Start near t = 0 trajectory pose
q0 = np.array([0.0, -1.2, 1.4, -0.2, 1.5708, 0.0])
amp = np.array([0.35, 0.20, 0.25, 0.15, 0.0, 0.0])
freq = 0.5  # Hz
omega = 2.0 * np.pi * freq

for adr, val in zip(qpos_adrs, q0):
    data.qpos[adr] = val

mujoco.mj_forward(model, data)

# Tune per joint (increase gently if tracking lags; reduce if oscillation occurs)
kp = np.array([120.0, 150.0, 100.0, 40.0, 30.0, 15.0])
kd = np.array([25.0, 30.0, 20.0, 8.0, 6.0, 3.0])

with mujoco.viewer.launch_passive(model, data) as viewer:
    while viewer.is_running():
        t = data.time

        # Smooth sinusoidal joint trajectory: q_des(t) and qd_des(t)
        q_des = q0 + amp * np.sin(omega * t)
        qd_des = amp * omega * np.cos(omega * t)

        q_cur = np.array([data.qpos[adr] for adr in qpos_adrs])
        qd_cur = np.array([data.qvel[adr] for adr in qvel_adrs])

        # Gravity + Coriolis/centrifugal compensation term
        tau_bias = np.array([data.qfrc_bias[adr] for adr in qvel_adrs])

        tau_cmd = kp * (q_des - q_cur) + kd * (qd_des - qd_cur) + tau_bias

        for aid, u in zip(act_ids, tau_cmd):
            if aid != -1:
                low, high = model.actuator_ctrlrange[aid]
                data.ctrl[aid] = float(np.clip(u, low, high))

        mujoco.mj_step(model, data)
        viewer.sync()