from dataclasses import dataclass
import mujoco
import numpy as np

ARM_JOINTS = [
    "shoulder_pan_joint",
    "shoulder_lift_joint",
    "elbow_joint",
    "wrist_1_joint",
    "wrist_2_joint",
    "wrist_3_joint",
]
ARM_ACTUATORS = [
    "shoulder_pan",
    "shoulder_lift",
    "elbow",
    "wrist_1",
    "wrist_2",
    "wrist_3",
]


@dataclass
class RobotHandle:
    model: mujoco.MjModel
    data: mujoco.MjData
    qpos_adrs: list[int]
    qvel_adrs: list[int]
    act_ids: list[int]
    ee_site_id: int
    force_sensor_adr: int | None
    torque_sensor_adr: int | None
    gripper_act_id: int
    gripper_body_ids: set[int]
    gripper_mass: float

    def get_state(self) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        q = np.array([self.data.qpos[adr] for adr in self.qpos_adrs])
        qd = np.array([self.data.qvel[adr] for adr in self.qvel_adrs])
        bias = np.array([self.data.qfrc_bias[adr] for adr in self.qvel_adrs])
        return q, qd, bias

    def set_qpos(self, q_target: np.ndarray) -> None:
        for adr, val in zip(self.qpos_adrs, q_target):
            self.data.qpos[adr] = float(val)
        mujoco.mj_forward(self.model, self.data)

    def apply_torques(self, tau_cmd: np.ndarray) -> None:
        for aid, u in zip(self.act_ids, tau_cmd):
            if aid != -1:
                low, high = self.model.actuator_ctrlrange[aid]
                self.data.ctrl[aid] = float(np.clip(u, low, high))

    def get_ee_pose_vel(self) -> tuple[np.ndarray, np.ndarray]:
        ee_pos = self.data.site_xpos[self.ee_site_id].copy()
        vel6 = np.zeros(6)
        mujoco.mj_objectVelocity(
            self.model,
            self.data,
            mujoco.mjtObj.mjOBJ_SITE,
            self.ee_site_id,
            vel6,
            0,  # world frame
        )
        ee_lin_vel = vel6[3:6].copy()
        return ee_pos, ee_lin_vel

    def get_wrist_ft(self) -> tuple[np.ndarray, np.ndarray]:
        force = np.zeros(3)
        torque = np.zeros(3)
        if self.force_sensor_adr is not None:
            force = self.data.sensordata[self.force_sensor_adr : self.force_sensor_adr + 3].copy()
        if self.torque_sensor_adr is not None:
            torque = self.data.sensordata[self.torque_sensor_adr : self.torque_sensor_adr + 3].copy()
        return force, torque

    def get_compensated_wrist_ft(
            self,
        ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
            """
            Returns:
                raw_f, raw_t: raw wrist force (N) and torque (N*m) in sensor frame
                comp_f, comp_t: gripper gravity + linear/angular inertial compensated force & torque
            """
            raw_f, raw_t = self.get_wrist_ft()

            # Aggiorna le accelerazioni post-vincolo (cacc)
            mujoco.mj_rnePostConstraint(self.model, self.data)

            g_world = self.model.opt.gravity.copy()
            site_pos = self.data.site_xpos[self.ee_site_id]
            rot_site = self.data.site_xmat[self.ee_site_id].reshape(3, 3)

            f_grip_world = np.zeros(3)
            t_grip_world = np.zeros(3)

            acc6 = np.zeros(6)  # [ang_acc(3), lin_acc(3)]
            vel6 = np.zeros(6)  # [ang_vel(3), lin_vel(3)]

            for b in self.gripper_body_ids:
                m_b = float(self.model.body_mass[b])
                if m_b <= 0.0:
                    continue

                mujoco.mj_objectAcceleration(
                    self.model,
                    self.data,
                    mujoco.mjtObj.mjOBJ_BODY,
                    b,
                    acc6,
                    0,  # world frame
                )
                mujoco.mj_objectVelocity(
                    self.model,
                    self.data,
                    mujoco.mjtObj.mjOBJ_BODY,
                    b,
                    vel6,
                    0,  # world frame
                )

                alpha_b = acc6[0:3]
                lin_acc_world = acc6[3:6] + g_world
                omega_b = vel6[0:3]

                # Forza lineare (gravità + accelerazione del COM) e momento del braccio r_b x f_b
                f_b = m_b * (lin_acc_world - g_world)
                r_b = self.data.xipos[b] - site_pos

                # Tensore d'inerzia del corpo b espresso nel frame mondo
                rot_b = self.data.ximat[b].reshape(3, 3)
                inertia_world = rot_b @ np.diag(self.model.body_inertia[b]) @ rot_b.T

                # Coppia rotazionale: I * alpha + omega x (I * omega)
                t_rot_b = inertia_world @ alpha_b + np.cross(omega_b, inertia_world @ omega_b)

                f_grip_world += f_b
                t_grip_world += np.cross(r_b, f_b) + t_rot_b

            comp_f = raw_f - (rot_site.T @ f_grip_world)
            comp_t = raw_t - (rot_site.T @ t_grip_world)
            return raw_f, raw_t, comp_f, comp_t


    def get_grasp_force(self) -> tuple[float, float]:
        act_force = (
            float(self.data.actuator_force[self.gripper_act_id])
            if self.gripper_act_id != -1
            else 0.0
        )

        contact_force_vec = np.zeros(3)
        c_force = np.zeros(6)
        for i in range(self.data.ncon):
            con = self.data.contact[i]
            b1 = self.model.geom_bodyid[con.geom1]
            b2 = self.model.geom_bodyid[con.geom2]
            if b1 in self.gripper_body_ids or b2 in self.gripper_body_ids:
                mujoco.mj_contactForce(self.model, self.data, i, c_force)
                f_world = con.frame[:3, :3].T @ c_force[:3]
                contact_force_vec += f_world

        return act_force, float(np.linalg.norm(contact_force_vec))


def build_robot(
    arm_xml: str = "ur5e/ur7e.xml",
    gripper_xml: str = "robotiq_2f85/2f85.xml",
    site_name: str = "ft_sensor_site",
    gripper_prefix: str = "gripper-",
) -> RobotHandle:
    arm = mujoco.MjSpec.from_file(arm_xml)
    gripper = mujoco.MjSpec.from_file(gripper_xml)

    site = arm.site(site_name)
    arm.attach(gripper, prefix=gripper_prefix, suffix="", site=site)

    for act in arm.actuators:
        if act.name.startswith(gripper_prefix):
            continue
        act.gaintype = mujoco.mjtGain.mjGAIN_FIXED
        act.biastype = mujoco.mjtBias.mjBIAS_NONE
        act.gainprm[:] = 0.0
        act.gainprm[0] = 1.0
        act.biasprm[:] = 0.0
        act.ctrlrange = act.forcerange

    model = arm.compile()
    data = mujoco.MjData(model)

    q_ids = [mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, j) for j in ARM_JOINTS]
    qpos_adrs = [model.jnt_qposadr[j] for j in q_ids]
    qvel_adrs = [model.jnt_dofadr[j] for j in q_ids]
    act_ids = [mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_ACTUATOR, a) for a in ARM_ACTUATORS]

    ee_site_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_SITE, site_name)

    f_sid = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_SENSOR, "wrist_force")
    t_sid = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_SENSOR, "wrist_torque")
    force_sensor_adr = int(model.sensor_adr[f_sid]) if f_sid != -1 else None
    torque_sensor_adr = int(model.sensor_adr[t_sid]) if t_sid != -1 else None

    gripper_act_id = mujoco.mj_name2id(
        model, mujoco.mjtObj.mjOBJ_ACTUATOR, f"{gripper_prefix}fingers_actuator"
    )
    gripper_body_ids = {
        i
        for i in range(model.nbody)
        if mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_BODY, i).startswith(gripper_prefix)
    }
    gripper_mass = float(sum(model.body_mass[b] for b in gripper_body_ids))

    return RobotHandle(
        model=model,
        data=data,
        qpos_adrs=qpos_adrs,
        qvel_adrs=qvel_adrs,
        act_ids=act_ids,
        ee_site_id=ee_site_id,
        force_sensor_adr=force_sensor_adr,
        torque_sensor_adr=torque_sensor_adr,
        gripper_act_id=gripper_act_id,
        gripper_body_ids=gripper_body_ids,
        gripper_mass=gripper_mass,
    )