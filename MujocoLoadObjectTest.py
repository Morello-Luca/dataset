import mujoco

model = mujoco.MjModel.from_xml_path("mujoco_box_dataset/box_000.xml")
data = mujoco.MjData(model)
mujoco.mj_forward(model, data)

body_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "box_000")
geom_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_GEOM, "box_000_geom")

# Mass & inertial properties
print("Mass:", model.body_mass[body_id])
print("CoM offset (body_ipos):", model.body_ipos[body_id])
print("Principal inertia (body_inertia):", model.body_inertia[body_id])

# Full box dimensions (X, Y, Z) = 2 * half-extents (geom_size)
full_dimensions = 2.0 * model.geom_size[geom_id]
print("Half-extents (geom_size):", model.geom_size[geom_id])
print("Full dimensions (2 * geom_size):", full_dimensions)

# Initial pose from MjModel (body frame relative to parent/world)
print("Initial body pos:", model.body_pos[body_id])
print("Initial body quat (w, x, y, z):", model.body_quat[body_id])

# Current world pose from MjData (after mj_forward or mj_step)
print("World body pos (xpos):", data.xpos[body_id])
print("World body quat (xquat):", data.xquat[body_id])
print("World body rotmat (xmat):\n", data.xmat[body_id].reshape(3, 3))

# Geom world pose (accounts for any local geom_pos / geom_quat offset)
print("World geom pos (geom_xpos):", data.geom_xpos[geom_id])
print("World geom rotmat (geom_xmat):\n", data.geom_xmat[geom_id].reshape(3, 3))