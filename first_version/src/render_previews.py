#!/usr/bin/env python3
"""Render deterministic CPU-only PNG previews from the print-ready STL files."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image, ImageColor

import city_of_tomorrow as model


ROOT = Path(__file__).resolve().parents[1]
EXPORTS = ROOT / "exports"
PREVIEWS = ROOT / "previews"
# Sloučená first_version/: hranatá základna je uložená jako base_square.*.
EXPORT_FILE_NAMES = {"base": "base_square"}

COLORS = {
    "base": "#B6BCC5",
    "center_retainer": "#666A70",
    "corner_cover": "#9FAAB8",
    "ring_A": "#E9B949",
    "ring_B": "#45A06B",
    "ring_C": "#4E79A7",
    "idler_small": "#F28E2B",
    "idler_large": "#E15759",
}


def _load(name: str) -> trimesh.Trimesh:
    mesh = trimesh.load_mesh(EXPORTS / f"{EXPORT_FILE_NAMES.get(name, name)}.stl", process=False)
    if isinstance(mesh, trimesh.Scene):
        mesh = mesh.to_mesh()
    return mesh.copy()


def _translation(x: float, y: float, z: float) -> np.ndarray:
    matrix = np.eye(4)
    matrix[:3, 3] = (x, y, z)
    return matrix


def _rotation_z(angle_degrees: float) -> np.ndarray:
    a = math.radians(angle_degrees)
    c, s = math.cos(a), math.sin(a)
    return np.array(
        [[c, -s, 0, 0], [s, c, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]],
        dtype=float,
    )


def _restore_ring_from_print_orientation(mesh: trimesh.Trimesh) -> trimesh.Trimesh:
    # STL rings are delivered smooth-face-down.  Inverse of the export
    # transform: (x, y, z)_print = (x, -y, PART_TOP_Z-z)_assembly_local.
    inverse = np.array(
        [[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, model.PART_TOP_Z], [0, 0, 0, 1]],
        dtype=float,
    )
    mesh.apply_transform(inverse)
    return mesh


def _component_meshes(exploded: bool = False) -> list[tuple[str, trimesh.Trimesh, str]]:
    z_gear = model.ASSEMBLY_GEAR_BOTTOM_Z
    offsets = {
        "idlers": 13.0 if exploded else 0.0,
        "ring_A": 31.0 if exploded else 0.0,
        "ring_B": 48.0 if exploded else 0.0,
        "ring_C": 65.0 if exploded else 0.0,
    }
    result: list[tuple[str, trimesh.Trimesh, str]] = [
        ("base", _load("base"), COLORS["base"]),
        (
            "center_retainer",
            _load("center_retainer"),
            COLORS["center_retainer"],
        ),
    ]
    frame_inverse = np.array(
        [[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, model.ASSEMBLY_TOP_Z], [0, 0, 0, 1]],
        dtype=float,
    )
    frame_master = _load("corner_cover")
    frame_master.apply_transform(frame_inverse)
    for n in range(4):
        mesh = frame_master.copy()
        mesh.apply_transform(_rotation_z(90*n))
        if exploded:
            x, y = model._xy(25.0, 45+90*n)
            mesh.apply_transform(_translation(x, y, 80.0))
        result.append((f"corner_cover_{n+1}", mesh, COLORS["corner_cover"]))

    for name in ("ring_A", "ring_B", "ring_C"):
        mesh = _restore_ring_from_print_orientation(_load(name))
        mesh.apply_transform(_translation(0, 0, z_gear + offsets[name]))
        result.append((name, mesh, COLORS[name]))

    small_master = _load("idler_small")
    for index, angle in enumerate(model.SMALL_IDLER_ANGLES, start=1):
        mesh = small_master.copy()
        x, y = model._xy(model.R_SMALL_IDLER_CENTERS, angle)
        mesh.apply_transform(_rotation_z(180.0 / model.N_AB_IDLER))
        mesh.apply_transform(_translation(x, y, z_gear + offsets["idlers"]))
        result.append((f"idler_small_{index}", mesh, COLORS["idler_small"]))

    large_master = _load("idler_large")
    for index, angle in enumerate(model.LARGE_IDLER_ANGLES, start=1):
        mesh = large_master.copy()
        x, y = model._xy(model.R_LARGE_IDLER_CENTERS, angle)
        mesh.apply_transform(_rotation_z(180.0 / model.N_BC_IDLER))
        mesh.apply_transform(_translation(x, y, z_gear + offsets["idlers"]))
        result.append((f"idler_large_{index}", mesh, COLORS["idler_large"]))
    if not exploded:
        for name,wp,color in model.hardware_components():
            vertices,faces = wp.val().tessellate(0.025)
            mesh = trimesh.Trimesh(vertices=[[v.x,v.y,v.z] for v in vertices],faces=faces,process=True)
            result.append((name,mesh,color))
    return result


def _render(
    components: list[tuple[str, trimesh.Trimesh, str]],
    output: Path,
    *,
    elevation: float,
    azimuth: float,
    transparent_moving_parts: bool = False,
    face_target_per_component: int = 100_000,
) -> None:
    """True orthographic CPU z-buffer, rather than triangle-average sorting.

    Average-depth painters incorrectly paint the bottom of a large CAD face
    over its top when a surface has holes. Keep every facet and determine
    visibility per pixel; no fabricated mesh or image generation is involved.
    """
    output.parent.mkdir(parents=True, exist_ok=True)
    el, az = math.radians(elevation), math.radians(azimuth)
    u = np.array([-math.sin(az), math.cos(az), 0.0])
    v = np.array([-math.sin(el)*math.cos(az), -math.sin(el)*math.sin(az), math.cos(el)])
    d = np.array([math.cos(el)*math.cos(az), math.cos(el)*math.sin(az), math.sin(el)])
    camera = np.column_stack((u,v,d))
    projected = [mesh.vertices @ camera for _,mesh,_ in components]
    lower = np.min(np.concatenate(projected), axis=0)
    upper = np.max(np.concatenate(projected), axis=0)
    width, height = 1560, 1320
    scale = min((width-130)/(upper[0]-lower[0]), (height-130)/(upper[1]-lower[1]))
    centre = (upper+lower)/2
    background = np.array(ImageColor.getrgb("#F5F7FA"), dtype=float)
    buffers = [(np.tile(background,(height,width,1)), np.full((height,width),-np.inf))]
    if transparent_moving_parts:
        buffers.append((np.tile(background,(height,width,1)), np.full((height,width),-np.inf)))
    light = np.array([-0.35,-0.55,0.9]); light /= np.linalg.norm(light)
    fill = np.array([0.6,0.8,0.6]); fill /= np.linalg.norm(fill)
    for name,mesh,color in components:
        print(f"Rendering {output.name}: {name}", flush=True)
        image_buffer, depth = buffers[1 if transparent_moving_parts and name.startswith("ring_") else 0]
        xyz = mesh.vertices @ camera
        xyz[:,0] = (xyz[:,0]-centre[0])*scale+width/2
        xyz[:,1] = height/2-(xyz[:,1]-centre[1])*scale
        normals = mesh.face_normals
        front = np.flatnonzero(normals @ d > 1e-9)
        shades = 0.45 + 0.38*np.maximum(0,normals @ light) + 0.17*np.maximum(0,normals @ fill)
        # A depth cue makes the actual pocket floors visible in an exact top
        # view, where vertical cavity walls otherwise occupy zero pixels.
        cavity_floor = (normals[:,2]>0.8)&(mesh.triangles[:,:,2].mean(axis=1)<mesh.bounds[1,2]-0.10)
        shades[cavity_floor] *= 0.65
        material = np.array(ImageColor.getrgb(color),dtype=float)
        for face_index in front:
            triangle = xyz[mesh.faces[face_index]]
            xmin = max(0,int(math.floor(triangle[:,0].min())))
            xmax = min(width-1,int(math.ceil(triangle[:,0].max())))
            ymin = max(0,int(math.floor(triangle[:,1].min())))
            ymax = min(height-1,int(math.ceil(triangle[:,1].max())))
            x0,y0,z0 = triangle[0]; x1,y1,z1 = triangle[1]; x2,y2,z2 = triangle[2]
            denominator = (y1-y2)*(x0-x2)+(x2-x1)*(y0-y2)
            if abs(denominator) < 1e-9 or xmin>xmax or ymin>ymax:
                continue
            xs = np.arange(xmin,xmax+1)[None,:]+0.5
            ys = np.arange(ymin,ymax+1)[:,None]+0.5
            a = ((y1-y2)*(xs-x2)+(x2-x1)*(ys-y2))/denominator
            b = ((y2-y0)*(xs-x2)+(x0-x2)*(ys-y2))/denominator
            c = 1-a-b
            z = a*z0+b*z1+c*z2
            old_depth = depth[ymin:ymax+1,xmin:xmax+1]
            mask = (a>=-1e-7)&(b>=-1e-7)&(c>=-1e-7)&(z>old_depth)
            if np.any(mask):
                old_depth[mask] = z[mask]
                image_buffer[ymin:ymax+1,xmin:xmax+1][mask] = material*shades[face_index]
    pixels, depth = buffers[0]
    if transparent_moving_parts:
        upper_pixels,upper_depth = buffers[1]
        mask = upper_depth>depth
        pixels[mask] = 0.30*upper_pixels[mask]+0.70*pixels[mask]
    bitmap = Image.fromarray(np.clip(pixels,0,255).astype(np.uint8))
    bitmap.resize((1300,1100),Image.Resampling.LANCZOS).save(output)


def main() -> int:
    assembled = _component_meshes(exploded=False)
    exploded = _component_meshes(exploded=True)
    _render(
        assembled,
        PREVIEWS / "assembly_isometric.png",
        elevation=27,
        azimuth=-48,
    )
    _render(
        assembled,
        PREVIEWS / "assembly_top.png",
        elevation=90,
        azimuth=-90,
    )
    _render(
        assembled,
        PREVIEWS / "mechanism_transparent.png",
        elevation=29,
        azimuth=-48,
        transparent_moving_parts=True,
    )
    _render(
        exploded,
        PREVIEWS / "assembly_exploded_underside.png",
        elevation=-23,
        azimuth=-48,
    )
    print(f"Rendered 4 previews to {PREVIEWS}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
