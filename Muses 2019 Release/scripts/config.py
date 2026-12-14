from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def resolve_project_path(path_str: str | Path) -> Path:
    """Resolve a path relative to PROJECT_ROOT if not already absolute."""
    p = Path(path_str)
    return p if p.is_absolute() else PROJECT_ROOT / p


@dataclass(frozen=True)
class SceneConfig:
    timestep: float = 0.002
    gravity: tuple[float, float, float] = (0.0, 0.0, -9.81)
    integrator: str = "implicitfast"
    cone: str = "elliptic"
    impratio: float = 10.0
    add_ground: bool = True
    add_skybox: bool = True


@dataclass(frozen=True)
class RobotConfig:
    arm_xml: str = "ur5e/ur7e.xml"
    gripper_xml: str = "robotiq_2f85/2f85.xml"
    site_name: str = "ft_sensor_site"
    gripper_prefix: str = "gripper-"
    q0_seed: tuple[float, ...] = (0.0, -1.2, 1.4, -0.2, 1.5708, 0.0)
    kp: tuple[float, ...] = (120.0, 150.0, 100.0, 40.0, 30.0, 15.0)
    kd: tuple[float, ...] = (25.0, 30.0, 20.0, 8.0, 6.0, 3.0)


@dataclass(frozen=True)
class ObjectConfig:
    object_id: str | None = "box_000"
    dataset_dir: str = "Object Dataset"
    spawn_xy: tuple[float, float] = (0.45, 0.0)
    spawn_z: float | None = None  # None -> rests on ground plane (z = half_z)
    spawn_quat: tuple[float, float, float, float] = (1.0, 0.0, 0.0, 0.0)


@dataclass(frozen=True)
class GraspConfig:
    enabled: bool = True
    offset: tuple[float, float, float] = (0.0, 0.0, 0.0)
    offset_reference: str = "center"  # "center" or "com"
    approach: str = "top"  # "top" (gripper -Z_world)
    open_ctrl: float = 0.0
    close_ctrl: float = 255.0
    settle_duration: float = 0.4
    lift_height: float = 0.20
    lift_duration: float = 1.0
    pad_margin: float = 0.012


@dataclass(frozen=True)
class SimRunConfig:
    name: str
    trajectory_type: str = "lift_and_hold"
    output_dir: str = "experiments"
    duration: float = 3.0
    headless: bool = True
    verbose: bool = True
    seed: int | None = None
    scene: SceneConfig = field(default_factory=SceneConfig)
    robot: RobotConfig = field(default_factory=RobotConfig)
    obj: ObjectConfig = field(default_factory=ObjectConfig)
    grasp: GraspConfig = field(default_factory=GraspConfig)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def get_default_runs(
    object_id: str | None = "box_000",
    headless: bool = True,
    verbose: bool = True,
) -> list[SimRunConfig]:
    obj_cfg = ObjectConfig(object_id=object_id)
    return [
        SimRunConfig(
            name="run_1_sinusoid",
            trajectory_type="sinusoid",
            duration=5.0,
            headless=headless,
            verbose=verbose,
            obj=obj_cfg,
        ),
        SimRunConfig(
            name="run_2_harmonic",
            trajectory_type="harmonic",
            duration=5.0,
            headless=headless,
            verbose=verbose,
            obj=obj_cfg,
        ),
        SimRunConfig(
            name="run_3_smooth_sweep",
            trajectory_type="smooth_sweep",
            duration=5.0,
            headless=headless,
            verbose=verbose,
            obj=obj_cfg,
        ),
    ]
