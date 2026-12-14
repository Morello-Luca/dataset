from dataclasses import dataclass
from pathlib import Path
import xml.etree.ElementTree as ET

import mujoco
import numpy as np

from scripts.config import ObjectConfig, resolve_project_path


@dataclass(frozen=True)
class ObjectMetadata:
    object_id: str
    xml_path: str
    body_name: str
    joint_name: str
    geom_name: str
    half_extents: tuple[float, float, float]
    mass: float
    com_local: tuple[float, float, float]
    diaginertia: tuple[float, float, float]
    inertia_euler: tuple[float, float, float]
    rgba: tuple[float, float, float, float]
    friction: tuple[float, float, float]


@dataclass
class ObjectHandle:
    model: mujoco.MjModel
    data: mujoco.MjData
    metadata: ObjectMetadata
    body_id: int
    qpos_adr: int

    def get_pose(self) -> tuple[np.ndarray, np.ndarray]:
        pos = self.data.qpos[self.qpos_adr : self.qpos_adr + 3].copy()
        quat = self.data.qpos[self.qpos_adr + 3 : self.qpos_adr + 7].copy()
        return pos, quat

    def get_com_world(self) -> np.ndarray:
        return self.data.xipos[self.body_id].copy()

    def set_pose(self, pos: np.ndarray, quat: np.ndarray | None = None) -> None:
        self.data.qpos[self.qpos_adr : self.qpos_adr + 3] = pos
        if quat is not None:
            self.data.qpos[self.qpos_adr + 3 : self.qpos_adr + 7] = quat
        mujoco.mj_forward(self.model, self.data)


def _parse_vec(text: str | None, default: tuple[float, ...]) -> tuple[float, ...]:
    if not text:
        return default
    return tuple(float(x) for x in text.split())


def list_available_objects(dataset_dir: str | Path = "Object Dataset") -> list[str]:
    """Return sorted object IDs (XML file stems) in the object database."""
    root = resolve_project_path(dataset_dir)
    if not root.exists():
        return []
    return sorted(p.stem for p in root.glob("*.xml"))


def load_object_metadata(
    object_id: str,
    dataset_dir: str | Path = "Object Dataset",
) -> ObjectMetadata:
    """Parse an object XML from the database without modifying the XML file."""
    xml_path = resolve_project_path(dataset_dir) / f"{object_id}.xml"
    if not xml_path.exists():
        raise FileNotFoundError(f"Object '{object_id}' not found at {xml_path}")

    tree = ET.parse(xml_path)
    worldbody = tree.find("worldbody")
    if worldbody is None:
        raise ValueError(f"Object XML missing <worldbody>: {xml_path}")

    body_el = None
    for b in worldbody.findall("body"):
        if b.find("freejoint") is not None:
            body_el = b
            break
    if body_el is None:
        raise ValueError(f"Object XML missing freejoint <body>: {xml_path}")

    joint_el = body_el.find("freejoint")
    inertial_el = body_el.find("inertial")
    geom_el = body_el.find("geom")
    if joint_el is None or inertial_el is None or geom_el is None:
        raise ValueError(f"Incomplete body definition in {xml_path}")

    return ObjectMetadata(
        object_id=object_id,
        xml_path=str(xml_path),
        body_name=body_el.attrib["name"],
        joint_name=joint_el.attrib["name"],
        geom_name=geom_el.attrib["name"],
        half_extents=_parse_vec(geom_el.attrib.get("size"), (0.03, 0.05, 0.05)),  # type: ignore[arg-type]
        mass=float(inertial_el.attrib["mass"]),
        com_local=_parse_vec(inertial_el.attrib.get("pos"), (0.0, 0.0, 0.0)),  # type: ignore[arg-type]
        diaginertia=_parse_vec(inertial_el.attrib.get("diaginertia"), (1e-3, 1e-3, 1e-3)),  # type: ignore[arg-type]
        inertia_euler=_parse_vec(inertial_el.attrib.get("euler"), (0.0, 0.0, 0.0)),  # type: ignore[arg-type]
        rgba=_parse_vec(geom_el.attrib.get("rgba"), (0.7, 0.7, 0.7, 1.0)),  # type: ignore[arg-type]
        friction=_parse_vec(geom_el.attrib.get("friction"), (0.8, 0.005, 0.0001)),  # type: ignore[arg-type]
    )


def attach_object_to_spec(
    spec: mujoco.MjSpec,
    cfg: ObjectConfig,
) -> tuple[ObjectMetadata, tuple[float, float, float]]:
    """Inject the configured object body into spec at a deterministic spawn pose."""
    if not cfg.object_id:
        raise ValueError("ObjectConfig.object_id must be set when attaching an object.")

    meta = load_object_metadata(cfg.object_id, cfg.dataset_dir)
    spawn_z = cfg.spawn_z if cfg.spawn_z is not None else meta.half_extents[2]
    spawn_pos = (float(cfg.spawn_xy[0]), float(cfg.spawn_xy[1]), float(spawn_z))

    body = spec.worldbody.add_body()
    body.name = meta.body_name
    body.pos = list(spawn_pos)
    body.quat = list(cfg.spawn_quat)

    # Preserve exact off-center CoM and rotated principal inertia from the XML
    body.mass = meta.mass
    body.ipos = list(meta.com_local)
    body.inertia = list(meta.diaginertia)
    euler_rad = np.deg2rad(meta.inertia_euler)
    iquat = np.zeros(4)
    mujoco.mju_euler2Quat(iquat, euler_rad, "xyz")
    body.iquat = iquat.tolist()
    body.explicitinertial = True

    fj = body.add_freejoint()
    fj.name = meta.joint_name

    geom = body.add_geom()
    geom.name = meta.geom_name
    geom.type = mujoco.mjtGeom.mjGEOM_BOX
    geom.size = list(meta.half_extents)
    geom.rgba = list(meta.rgba)
    geom.friction = list(meta.friction)

    return meta, spawn_pos


def bind_object_handle(
    model: mujoco.MjModel,
    data: mujoco.MjData,
    metadata: ObjectMetadata,
) -> ObjectHandle:
    body_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, metadata.body_name)
    jnt_id = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, metadata.joint_name)
    qpos_adr = int(model.jnt_qposadr[jnt_id])
    return ObjectHandle(
        model=model,
        data=data,
        metadata=metadata,
        body_id=body_id,
        qpos_adr=qpos_adr,
    )
