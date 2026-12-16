
import mujoco
import mujoco.viewer

world = mujoco.MjSpec.from_file("../assets/scenes/empty_world.xml")   # Load the empty world
robot = mujoco.MjSpec.from_file("../assets/robots/UR/ur5e/ur7e.xml")  # Load robot


robot_root = robot.worldbody    # Find world body in robot model

world.attach( robot_root, prefix="ur_", frame=world.worldbody.add_frame() )  # Attach robot to world

model = world.compile() # Compile complete model

# Initialize simulation data
data = mujoco.MjData(model)

# Open viewer
with mujoco.viewer.launch_passive(model, data) as viewer:
    while viewer.is_running():
        mujoco.mj_step(model, data)
        viewer.sync()
