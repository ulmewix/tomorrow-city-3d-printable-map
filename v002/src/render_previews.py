#!/usr/bin/env python3
"""Render deterministic CPU-only PNG previews of v002 from the print-ready STL files."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import trimesh
from PIL import Image, ImageColor, ImageDraw, ImageFont
from shapely.geometry import Polygon

import city_of_tomorrow as model
import corner_crank as crank


ROOT = Path(__file__).resolve().parents[1]
EXPORTS = ROOT / "exports"
PREVIEWS = ROOT / "previews"

COLORS = {
    "base_square": "#B6BCC5",
    "center_retainer": "#666A70",
    "corner_cover_v001": "#9FAAB8",
    "corner_cover_crank_v001": "#9FAAB8",
    "corner_cover_v002": "#9FAAB8",
    "corner_cover_crank_v002": "#9FAAB8",
    "ring_A": "#E9B949",
    "ring_B": "#45A06B",
    "ring_C": "#4E79A7",
    "idler_small": "#F28E2B",
    "idler_large": "#E15759",
    "crank_chassis": "#5B6675",
    "crank_idler": "#F28E2B",
    "crank_dial_v001": "#E9B949",
    "crank_dial_v002": "#E9B949",
    "crank_pin": "#C44E52",
}
# The STL files are in print orientation.  Parts printed turned over were
# exported as (x, y, z)_print = (x, -y, top - z); the value is their top in
# their own coordinates.  The chassis was only moved down to the bed.
FLIPPED_TOP = {
    "ring_A": model.PART_TOP_Z,
    "ring_B": model.PART_TOP_Z,
    "ring_C": model.PART_TOP_Z,
    "corner_cover_v001": model.ASSEMBLY_TOP_Z,
    "corner_cover_crank_v001": model.ASSEMBLY_TOP_Z,
    "corner_cover_v002": model.ASSEMBLY_TOP_Z,
    "corner_cover_crank_v002": model.ASSEMBLY_TOP_Z,
    "crank_dial_v001": crank.DIAL_HEIGHT,
    "crank_dial_v002": crank.DIAL_HEIGHT + crank.DIAL_RIB_HEIGHT,
    "crank_pin": crank.CRANK_PIN_HEIGHT,
}
SHIFTED_BOTTOM = {"crank_chassis": crank.CHASSIS_BOTTOM_Z}
COVER_V002_LIFT = 34.0  # how far the preview of the covers V002 lifts one cover

Component = tuple[str, trimesh.Trimesh, str]


def _load(name: str) -> trimesh.Trimesh:
    """Part in its construction coordinates, restored from the print STL."""
    mesh = trimesh.load_mesh(EXPORTS / f"{name}.stl", process=False).copy()
    if name in FLIPPED_TOP:
        mesh.apply_transform(np.array(
            [[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, FLIPPED_TOP[name]], [0, 0, 0, 1]],
            dtype=float))
    elif name in SHIFTED_BOTTOM:
        mesh.apply_translation((0.0, 0.0, SHIFTED_BOTTOM[name]))
    return mesh


def _placed(mesh: trimesh.Trimesh, angle_degrees: float = 0.0, x: float = 0.0,
            y: float = 0.0, z: float = 0.0) -> trimesh.Trimesh:
    a = math.radians(angle_degrees)
    c, s = math.cos(a), math.sin(a)
    result = mesh.copy()
    result.apply_transform(np.array(
        [[c, -s, 0, x], [s, c, 0, y], [0, 0, 1, z], [0, 0, 0, 1]], dtype=float))
    return result


def _components(*, crank_cover_lift: float | None = 0.0, dial_lift: float = 0.0,
                idler_lift: float = 0.0, dial: str = "crank_dial_v001",
                covers: str = "v001") -> list[Component]:
    """All parts of the assembly; ``crank_cover_lift=None`` leaves that cover out.

    ``dial`` names the dial variant; only the dial V001 carries the crank pin.
    ``covers`` names the set of corner covers, "v001" or "v002" (puzzle lock).
    """
    z_gear = model.ASSEMBLY_GEAR_BOTTOM_Z
    result: list[Component] = [
        ("base", _load("base_square"), COLORS["base_square"]),
        ("center_retainer", _load("center_retainer"), COLORS["center_retainer"]),
    ]
    for name in ("ring_A", "ring_B", "ring_C"):
        result.append((name, _placed(_load(name), z=z_gear), COLORS[name]))
    small = _load("idler_small")
    for index, angle in enumerate(model.SMALL_IDLER_ANGLES, start=1):
        x, y = model._xy(model.R_SMALL_IDLER_CENTERS, angle)
        result.append((f"idler_small_{index}",
                       _placed(small, 180.0 / model.N_AB_IDLER, x, y, z_gear),
                       COLORS["idler_small"]))
    large = _load("idler_large")
    for index, angle in enumerate(model.LARGE_IDLER_ANGLES, start=1):
        x, y = model._xy(model.R_LARGE_IDLER_CENTERS, angle)
        result.append((f"idler_large_{index}",
                       _placed(large, 180.0 / model.N_BC_IDLER, x, y, z_gear),
                       COLORS["idler_large"]))
    cover = _load(f"corner_cover_{covers}")
    for index in (1, 2, 3):
        result.append((f"corner_cover_{index + 1}", _placed(cover, 90.0 * index),
                       COLORS[f"corner_cover_{covers}"]))
    if crank_cover_lift is not None:
        result.append(("corner_cover_crank",
                       _placed(_load(f"corner_cover_crank_{covers}"), z=crank_cover_lift),
                       COLORS[f"corner_cover_crank_{covers}"]))

    result.append(("crank_chassis", _load("crank_chassis"), COLORS["crank_chassis"]))
    angle, x, y, z = crank.idler_placement(0.0)
    result.append(("crank_idler", _placed(_load("crank_idler"), angle, x, y, z + idler_lift),
                   COLORS["crank_idler"]))
    angle, x, y, z = crank.dial_placement(0.0)
    result.append(("crank_dial", _placed(_load(dial), angle, x, y, z + dial_lift),
                   COLORS[dial]))
    if dial == "crank_dial_v001":
        pin = _placed(_load("crank_pin"), 0.0, -crank.CRANK_SOCKET_RADIUS, 0.0,
                      crank.DIAL_HEIGHT)
        result.append(("crank_pin", _placed(pin, angle, x, y, z + dial_lift),
                       COLORS["crank_pin"]))

    for name, shape, color in model.hardware_components():
        vertices, faces = shape.val().tessellate(0.025)
        mesh = trimesh.Trimesh(vertices=[[v.x, v.y, v.z] for v in vertices], faces=faces,
                               process=True)
        if crank_cover_lift is None and name.startswith("corner_M3x10_1_"):
            continue
        if crank_cover_lift and name.startswith("corner_M3x10_1_"):
            mesh.apply_translation((0.0, 0.0, crank_cover_lift + 12.0))
        result.append((name, mesh, color))
    return result


def _render(components: list[Component], output: Path, *, elevation: float, azimuth: float,
            focus: tuple[str, ...] = (), margin: float = 10.0,
            window: tuple[tuple[float, float, float], tuple[float, float, float]] | None = None,
            size: tuple[int, int] = (1560, 1320)) -> None:
    """True orthographic CPU z-buffer, as in v001 (visibility per pixel).

    ``focus`` names the components the picture is framed on; without it the
    whole model is shown.  ``window`` instead frames the picture on a box
    (lowest and highest corner in model coordinates), for a close-up.
    """
    output.parent.mkdir(parents=True, exist_ok=True)
    el, az = math.radians(elevation), math.radians(azimuth)
    u = np.array([-math.sin(az), math.cos(az), 0.0])
    v = np.array([-math.sin(el) * math.cos(az), -math.sin(el) * math.sin(az), math.cos(el)])
    d = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
    camera = np.column_stack((u, v, d))
    framed = [mesh.vertices @ camera for name, mesh, _ in components
              if not focus or name in focus]
    if window is not None:
        framed = [np.array([(x, y, z) for x in (window[0][0], window[1][0])
                            for y in (window[0][1], window[1][1])
                            for z in (window[0][2], window[1][2])]) @ camera]
    framing = margin if focus or window is not None else 0.0
    lower = np.min(np.concatenate(framed), axis=0)[:2] - framing
    upper = np.max(np.concatenate(framed), axis=0)[:2] + framing
    width, height = size
    scale = min((width - 130) / (upper[0] - lower[0]), (height - 130) / (upper[1] - lower[1]))
    centre = (upper + lower) / 2
    background = np.array(ImageColor.getrgb("#F5F7FA"), dtype=float)
    pixels = np.tile(background, (height, width, 1))
    depth = np.full((height, width), -np.inf)
    light = np.array([-0.35, -0.55, 0.9])
    light /= np.linalg.norm(light)
    fill = np.array([0.6, 0.8, 0.6])
    fill /= np.linalg.norm(fill)
    for name, mesh, color in components:
        xyz = mesh.vertices @ camera
        xyz[:, 0] = (xyz[:, 0] - centre[0]) * scale + width / 2
        xyz[:, 1] = height / 2 - (xyz[:, 1] - centre[1]) * scale
        normals = mesh.face_normals
        triangles = xyz[mesh.faces]
        visible = ((normals @ d > 1e-9)
                   & (triangles[:, :, 0].max(axis=1) >= 0)
                   & (triangles[:, :, 0].min(axis=1) <= width - 1)
                   & (triangles[:, :, 1].max(axis=1) >= 0)
                   & (triangles[:, :, 1].min(axis=1) <= height - 1))
        shades = (0.45 + 0.38 * np.maximum(0, normals @ light)
                  + 0.17 * np.maximum(0, normals @ fill))
        material = np.array(ImageColor.getrgb(color), dtype=float)
        for face_index in np.flatnonzero(visible):
            triangle = triangles[face_index]
            xmin = max(0, int(math.floor(triangle[:, 0].min())))
            xmax = min(width - 1, int(math.ceil(triangle[:, 0].max())))
            ymin = max(0, int(math.floor(triangle[:, 1].min())))
            ymax = min(height - 1, int(math.ceil(triangle[:, 1].max())))
            x0, y0, z0 = triangle[0]
            x1, y1, z1 = triangle[1]
            x2, y2, z2 = triangle[2]
            denominator = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
            if abs(denominator) < 1e-9 or xmin > xmax or ymin > ymax:
                continue
            xs = np.arange(xmin, xmax + 1)[None, :] + 0.5
            ys = np.arange(ymin, ymax + 1)[:, None] + 0.5
            a = ((y1 - y2) * (xs - x2) + (x2 - x1) * (ys - y2)) / denominator
            b = ((y2 - y0) * (xs - x2) + (x0 - x2) * (ys - y2)) / denominator
            c = 1 - a - b
            z = a * z0 + b * z1 + c * z2
            old_depth = depth[ymin:ymax + 1, xmin:xmax + 1]
            mask = (a >= -1e-7) & (b >= -1e-7) & (c >= -1e-7) & (z > old_depth)
            if np.any(mask):
                old_depth[mask] = z[mask]
                pixels[ymin:ymax + 1, xmin:xmax + 1][mask] = material * shades[face_index]
    bitmap = Image.fromarray(np.clip(pixels, 0, 255).astype(np.uint8))
    bitmap.resize((width * 5 // 6, height * 5 // 6), Image.Resampling.LANCZOS).save(output)
    print(f"Rendered {output.name}", flush=True)


def _section_polygons(mesh: trimesh.Trimesh, origin: np.ndarray, normal: np.ndarray,
                      u: np.ndarray, v: np.ndarray) -> list[Polygon]:
    section = mesh.section(plane_origin=origin, plane_normal=normal)
    if section is None:
        return []
    result = None
    for path in section.discrete:
        points = [(float(np.dot(p - origin, u)), float(np.dot(p - origin, v))) for p in path]
        if len(points) < 4:
            continue
        polygon = Polygon(points)
        if not polygon.is_valid:
            polygon = polygon.buffer(0)
        if polygon.is_empty:
            continue
        # Even-odd rule: an inner loop of the same part is a hole.
        result = polygon if result is None else result.symmetric_difference(polygon)
    if result is None:
        return []
    return [g for g in getattr(result, "geoms", [result])
            if g.geom_type == "Polygon" and g.area > 1e-6]


def _render_diagonal_section(components: list[Component], output: Path) -> None:
    """Vertical section through the crank corner along the 45 degree diagonal.

    Horizontal axis: distance from the city centre; vertical axis: height above
    the table.  The scale is in millimetres.
    """
    output.parent.mkdir(parents=True, exist_ok=True)
    s = math.sqrt(0.5)
    origin = np.zeros(3)
    normal = np.array([-s, s, 0.0])
    u = np.array([s, s, 0.0])
    v = np.array([0.0, 0.0, 1.0])
    r0, r1, z0, z1 = 108.0, 170.0, -3.0, 29.0
    scale = 26  # pixels per millimetre
    left, bottom, top = 70, 60, 20
    width = left + int((r1 - r0) * scale) + 20
    height = top + int((z1 - z0) * scale) + bottom
    image = Image.new("RGB", (width, height), "#FFFFFF")
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default(size=22)

    def point(p: tuple[float, float]) -> tuple[float, float]:
        return left + (p[0] - r0) * scale, top + (z1 - p[1]) * scale

    for _, mesh, color in components:
        for polygon in _section_polygons(mesh, origin, normal, u, v):
            draw.polygon([point(p) for p in polygon.exterior.coords], fill=color,
                         outline="#202020")
            for hole in polygon.interiors:
                draw.polygon([point(p) for p in hole.coords], fill="#FFFFFF",
                             outline="#202020")
    axis_y = top + (z1 - z0) * scale
    draw.line([(left, axis_y), (width - 20, axis_y)], fill="#000000", width=2)
    draw.line([(left, top), (left, axis_y)], fill="#000000", width=2)
    for r in range(int(r0), int(r1) + 1):
        x = left + (r - r0) * scale
        draw.line([(x, axis_y), (x, axis_y + (14 if r % 10 == 0 else 7))], fill="#000000")
        if r % 10 == 0:
            draw.text((x - 16, axis_y + 18), str(r), fill="#000000", font=font)
    for z in range(int(z0), int(z1) + 1):
        y = top + (z1 - z) * scale
        draw.line([(left - (14 if z % 5 == 0 else 7), y), (left, y)], fill="#000000")
        if z % 5 == 0:
            draw.text((left - 52, y - 12), str(z), fill="#000000", font=font)
    image.save(output)
    print(f"Rendered {output.name}", flush=True)


def main() -> int:
    assembled = _components()
    corner = ("crank_chassis", "crank_dial", "crank_pin", "crank_idler")
    _render(assembled, PREVIEWS / "assembly_isometric.png", elevation=27, azimuth=38)
    _render(assembled, PREVIEWS / "assembly_top.png", elevation=90, azimuth=-90)
    _render(assembled, PREVIEWS / "crank_corner.png", elevation=34, azimuth=62,
            focus=corner, margin=26.0)
    _render(_components(crank_cover_lift=None), PREVIEWS / "crank_corner_open.png",
            elevation=40, azimuth=62, focus=corner, margin=20.0)
    _render(_components(crank_cover_lift=95.0, dial_lift=30.0, idler_lift=10.0),
            PREVIEWS / "crank_corner_exploded.png", elevation=22, azimuth=62,
            focus=corner + ("corner_cover_crank",), margin=8.0)
    _render_diagonal_section(assembled, PREVIEWS / "crank_corner_section.png")
    _render(_components(dial="crank_dial_v002"), PREVIEWS / "crank_corner_dial_v002.png",
            elevation=38, azimuth=62, focus=("crank_dial",), margin=14.0)
    # Covers V002: the cover at 270 degrees lifted above its place, its knob
    # over the socket in the crank cover (the seam at 0 degrees).
    lifted = [(name, _placed(mesh, z=COVER_V002_LIFT) if name == "corner_cover_4" else mesh,
               color) for name, mesh, color in _components(covers="v002")]
    _render(lifted, PREVIEWS / "corner_covers_v002.png", elevation=58, azimuth=80,
            window=((crank.LOCK_RADIUS - 14.0, -12.0, 0.0),
                    (crank.LOCK_RADIUS + 10.0, 16.0, model.ASSEMBLY_TOP_Z + COVER_V002_LIFT)),
            margin=2.0)
    print(f"Rendered 8 previews to {PREVIEWS}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
