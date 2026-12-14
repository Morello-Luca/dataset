import mujoco

from scripts.config import SceneConfig


def create_scene_spec(cfg: SceneConfig | None = None) -> mujoco.MjSpec:
    """Create the base MuJoCo scene MjSpec (options, lighting, skybox, ground plane)."""
    cfg = cfg or SceneConfig()
    spec = mujoco.MjSpec()
    spec.modelname = "manipulation_scene"

    spec.option.timestep = cfg.timestep
    spec.option.gravity = list(cfg.gravity)
    if cfg.integrator == "implicitfast":
        spec.option.integrator = mujoco.mjtIntegrator.mjINT_IMPLICITFAST
    if cfg.cone == "elliptic":
        spec.option.cone = mujoco.mjtCone.mjCONE_ELLIPTIC
    spec.option.impratio = cfg.impratio

    spec.visual.headlight.diffuse = [0.6, 0.6, 0.6]
    spec.visual.headlight.ambient = [0.1, 0.1, 0.1]
    spec.visual.headlight.specular = [0.0, 0.0, 0.0]
    spec.visual.rgba.haze = [0.15, 0.25, 0.35, 1.0]
    spec.visual.global_.azimuth = 120.0
    spec.visual.global_.elevation = -20.0

    if cfg.add_skybox:
        sky = spec.add_texture()
        sky.name = "skybox"
        sky.type = mujoco.mjtTexture.mjTEXTURE_SKYBOX
        sky.builtin = mujoco.mjtBuiltin.mjBUILTIN_GRADIENT
        sky.rgb1 = [0.3, 0.5, 0.7]
        sky.rgb2 = [0.0, 0.0, 0.0]
        sky.width = 512
        sky.height = 3072

    if cfg.add_ground:
        tex = spec.add_texture()
        tex.name = "groundplane"
        tex.type = mujoco.mjtTexture.mjTEXTURE_2D
        tex.builtin = mujoco.mjtBuiltin.mjBUILTIN_CHECKER
        tex.mark = mujoco.mjtMark.mjMARK_EDGE
        tex.rgb1 = [0.2, 0.3, 0.4]
        tex.rgb2 = [0.1, 0.2, 0.3]
        tex.markrgb = [0.8, 0.8, 0.8]
        tex.width = 300
        tex.height = 300

        mat = spec.add_material()
        mat.name = "groundplane"
        mat.textures[mujoco.mjtTextureRole.mjTEXROLE_RGB] = "groundplane"
        mat.texuniform = True
        mat.texrepeat = [5.0, 5.0]
        mat.reflectance = 0.2

        floor = spec.worldbody.add_geom()
        floor.name = "floor"
        floor.type = mujoco.mjtGeom.mjGEOM_PLANE
        floor.size = [0.0, 0.0, 0.05]
        floor.material = "groundplane"

    light1 = spec.worldbody.add_light()
    light1.pos = [0.0, -1.0, 2.0]
    light1.dir = [0.0, 0.7, -0.7]

    light2 = spec.worldbody.add_light()
    light2.pos = [0.0, 0.0, 1.5]
    light2.dir = [0.0, 0.0, -1.0]
    light2.type = mujoco.mjtLightType.mjLIGHT_DIRECTIONAL

    return spec
