import json
import math
import os
import xml.etree.ElementTree as ET
from xml.dom import minidom
import numpy as np


def solid_box_inertia(half_extents: np.ndarray, mass: float) -> np.ndarray:
    """Principal moments of inertia for a uniform solid box with full side lengths 2*half_extents."""
    lx, ly, lz = 2.0 * half_extents
    ixx = (mass / 12.0) * (ly**2 + lz**2)
    iyy = (mass / 12.0) * (lx**2 + lz**2)
    izz = (mass / 12.0) * (lx**2 + ly**2)
    return np.array([ixx, iyy, izz], dtype=float)


def enforce_inertia_triangle(inertia: np.ndarray, eps: float = 1e-6) -> np.ndarray:
    """Ensure principal inertias are positive and satisfy triangle inequalities."""
    vals = np.maximum(np.asarray(inertia, dtype=float), eps)
    # Sort descending so largest is tested against sum of other two
    order = np.argsort(vals)[::-1]
    s = vals[order]
    if s[0] >= s[1] + s[2]:
        s[0] = s[1] + s[2] - eps
    out = np.empty_like(vals)
    out[order] = s
    return out


def sample_half_extents_with_consistent_side(
    rng: np.random.Generator,
    grasp_axis: str = "x",
    max_grasp_half_extent: float = 0.0425,  # half of 0.085 m (85 mm max stroke)
) -> np.ndarray:
    """Sample half-extents (m), keeping a consistent side ('x' or 'y') within the 85 mm stroke."""
    if grasp_axis not in ("x", "y"):
        raise ValueError("grasp_axis must be 'x' or 'y'")

    half_extents = rng.uniform(0.04, 0.12, size=3)
    grasp_idx = 0 if grasp_axis == "x" else 1
    half_extents[grasp_idx] = rng.uniform(0.008, max_grasp_half_extent)
    return half_extents


def build_box_xml(
    name: str,
    half_extents: np.ndarray,
    mass: float,
    com_offset: np.ndarray,
    diag_inertia: np.ndarray,
    inertia_euler_deg: np.ndarray,
    rgba: tuple[float, float, float, float],
    friction: tuple[float, float, float] = (0.8, 0.005, 0.0001),
) -> str:
    root = ET.Element("mujoco", model=name)
    ET.SubElement(root, "option", timestep="0.002", gravity="0 0 -9.81")

    worldbody = ET.SubElement(root, "worldbody")
    ET.SubElement(worldbody, "light", pos="0 0 3", dir="0 0 -1")
    ET.SubElement(
        worldbody,
        "geom",
        name="floor",
        type="plane",
        size="2 2 0.1",
        rgba="0.85 0.85 0.85 1",
    )

    # Spawn box slightly above floor so free fall / settling is visible
    spawn_z = float(half_extents[2]) + 0.05
    body = ET.SubElement(worldbody, "body", name=name, pos=f"0 0 {spawn_z:.6f}")
    ET.SubElement(body, "freejoint", name=f"{name}_joint")

    # Inertial frame: pos is CoM relative to body origin; euler rotates principal axes if desired
    ET.SubElement(
        body,
        "inertial",
        pos=f"{com_offset[0]:.6f} {com_offset[1]:.6f} {com_offset[2]:.6f}",
        mass=f"{mass:.6f}",
        diaginertia=f"{diag_inertia[0]:.8f} {diag_inertia[1]:.8f} {diag_inertia[2]:.8f}",
        euler=f"{inertia_euler_deg[0]:.4f} {inertia_euler_deg[1]:.4f} {inertia_euler_deg[2]:.4f}",
    )

    ET.SubElement(
        body,
        "geom",
        name=f"{name}_geom",
        type="box",
        size=f"{half_extents[0]:.6f} {half_extents[1]:.6f} {half_extents[2]:.6f}",
        rgba=f"{rgba[0]:.3f} {rgba[1]:.3f} {rgba[2]:.3f} {rgba[3]:.3f}",
        friction=f"{friction[0]} {friction[1]} {friction[2]}",
    )

    raw_xml = ET.tostring(root, encoding="unicode")
    return minidom.parseString(raw_xml).toprettyxml(indent="  ")


def generate_box_dataset(
    out_dir: str = "mujoco_box_dataset",
    num_boxes: int = 50,
    seed: int = 42,
    grasp_axis: str = "x",
) -> None:
    os.makedirs(out_dir, exist_ok=True)
    rng = np.random.default_rng(seed)
    manifest = []

    for idx in range(num_boxes):
        box_id = f"box_{idx:03d}"
        # Keep grasp_axis ('x' or 'y') half-extent <= 0.0425 m (<= 85 mm full width)
        half_extents = sample_half_extents_with_consistent_side(rng, grasp_axis=grasp_axis)
        mass = float(rng.uniform(0.2, 5.0))

        # Keep CoM offset strictly inside the box bounds (with safety margin)
        com_ratio = rng.uniform(-0.65, 0.65, size=3)
        com_offset = com_ratio * half_extents

        # Start from solid-box inertia, scale each axis independently, then enforce triangle inequality
        base_inertia = solid_box_inertia(half_extents, mass)
        inertia_scale = rng.uniform(0.4, 2.2, size=3)
        diag_inertia = enforce_inertia_triangle(base_inertia * inertia_scale)

        inertia_euler_deg = rng.uniform(-30.0, 30.0, size=3)
        # Map mass roughly to a cool-to-warm color for quick visual inspection
        norm_m = np.clip((mass - 0.2) / (5.0 - 0.2), 0.0, 1.0)
        rgba = (float(0.2 + 0.75 * norm_m), 0.45, float(0.95 - 0.75 * norm_m), 1.0)

        xml_str = build_box_xml(
            name=box_id,
            half_extents=half_extents,
            mass=mass,
            com_offset=com_offset,
            diag_inertia=diag_inertia,
            inertia_euler_deg=inertia_euler_deg,
            rgba=rgba,
        )

        xml_rel_path = f"{box_id}.xml"
        with open(os.path.join(out_dir, xml_rel_path), "w", encoding="utf-8") as f:
            f.write(xml_str)

        manifest.append(
            {
                "id": box_id,
                "file": xml_rel_path,
                "grasp_axis": grasp_axis,
                "half_extents_m": half_extents.tolist(),
                "mass_kg": mass,
                "com_offset_m": com_offset.tolist(),
                "diaginertia_kg_m2": diag_inertia.tolist(),
                "inertia_euler_deg": inertia_euler_deg.tolist(),
            }
        )

    with open(os.path.join(out_dir, "dataset_manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print(f"Generated {num_boxes} box MJCF models in '{out_dir}/'")


if __name__ == "__main__":
    generate_box_dataset(grasp_axis="x")