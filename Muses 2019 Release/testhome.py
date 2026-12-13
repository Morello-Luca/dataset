import mujoco
import mujoco.viewer

import numpy as np

arm = mujoco.MjSpec.from_file("ur5e/ur7e.xml")
gripper = mujoco.MjSpec.from_file("robotiq_2f85/2f85.xml")

site = arm.site("ft_sensor_site")
arm.attach(gripper, prefix="gripper-", suffix="", site=site)



model = arm.compile()
data = mujoco.MjData(model)

arm_joints = ["shoulder_pan_joint","shoulder_lift_joint","elbow_joint","wrist_1_joint","wrist_2_joint","wrist_3_joint"]
arm_actuators = ["shoulder_pan","shoulder_lift","elbow","wrist_1","wrist_2","wrist_3",]

















arm_home_qpos = [1.0, 0.0, 1.0, 0.0, 1.0, 0.0]

for jname, aname, val in zip(arm_joints, arm_actuators, arm_home_qpos):
    jid = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, jname)
    if jid != -1:
        data.qpos[model.jnt_qposadr[jid]] = val

    aid = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_ACTUATOR, aname)
    if aid != -1:
        data.ctrl[aid] = val

gripper_joint_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, "gripper-right_driver_joint")
if gripper_joint_id != -1:
    low, high = model.jnt_range[gripper_joint_id]
    data.qpos[model.jnt_qposadr[gripper_joint_id]] = min(0.5, high) if high > low else 0.0

gripper_act_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_ACTUATOR, "gripper-fingers_actuator")
if gripper_act_id != -1:
    data.ctrl[gripper_act_id] = 255.0

mujoco.mj_forward(model, data)

with mujoco.viewer.launch_passive(model, data) as viewer:
    while viewer.is_running():
        mujoco.mj_step(model, data)
        viewer.sync()

