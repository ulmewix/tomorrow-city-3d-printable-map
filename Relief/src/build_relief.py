#!/usr/bin/env python3
"""Relief of the city 1 : 50 000 for the top faces of the gearbox.

Builds the printable parts from the table of building footprints and writes
them as STL files in print orientation (plate down, buildings up):

    relief_A, relief_B, relief_C     the city on ring A, B and C
    relief_osa                       the central tower, a loose insert
    relief_A/B/C_test_segment        one wedge cut out of the three rings

    python build_relief.py FOOTPRINTS.csv [--out ../exports]

The table is not a part of this repository.  Every row of it is exactly one
building; nothing is added and the heights are not exaggerated.

Units are model millimetres, 1 mm = 50 m.  The origin is the city centre, +Y is
twelve o'clock of the map and the sectors are numbered clockwise.  Inside this
module z = 0 is the street; the files are moved up so that the plate starts at
z = 0.  The letters A-L are the belts of the city, the rings of the gearbox are
A (belts A-D), B (E-H) and C (I-L).

The relief is an add-on.  It takes nothing from v001/ or v002/ and changes
nothing there; the dimensions it shares with the gearbox are listed under
"INTERFACE" and are checked against the exported parts by verify_relief.py.
"""

from __future__ import annotations

import argparse
import csv
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from manifold3d import CrossSection, Error, Manifold, Mesh, OpType


# ============================================================================
# MAP
# ============================================================================

SCALE = 1.0 / 50.0  # model millimetres per real metre
SECTORS = dict(A=4, B=8, C=16, D=16, E=32, F=32, G=32, H=32, I=64, J=64, K=64, L=64)
STREET_HALF = 25.0  # m, half width of the street on every sector border

# A step of a tower narrower than this is merged with the one below.  The
# description says 40 m; 39 m (0.78 mm) keeps the step of 38 towers whose
# narrow end is 39.1 m, that is 0.02 mm short on the model.
STAGE_MIN = 39.0
NARROW_CROWN = {("A2", 1), ("A4", 1)}  # two landmarks with a crown 26 % wide

OSA_STEPS = ((50.0, 160.0), (42.5, 310.0), (32.5, 430.0), (25.0, 500.0))  # radius, top
WALL = (5960.0, 6000.0, 40.0)  # rim of the city: inner and outer radius, height
RIVER = (3875.0, 3975.0, 10.0)  # inner and outer radius, depth
BRIDGE_WIDTHS = (50.0, 40.0)  # main and secondary bridges take turns
BRIDGES = 64

# ============================================================================
# INTERFACE (dimensions given by the gearbox)
# ============================================================================

BELTS = dict(A="ABCD", B="EFGH", C="IJKL")
# The plates end 0.5 mm from R40 and R80, so a 1 mm gap stays between them, in
# place of the ring streets D/E and H/I.  The gaps of the rings are 0.5 mm.
EDGES = dict(A=(0.0, 39.5), B=(40.5, 79.5), C=(80.5, 120.0))
MAGNET_RADII = dict(A=19.875, B=60.0, C=100.125)

# ============================================================================
# PRINTED PARTS
# ============================================================================

# 2.02 mm, not 2.00: with a first layer of 0.2 mm and layers of 0.08 mm the
# middle of a layer would lie exactly in the street and in every flat roof, and
# rounding in the slicer would decide whether the layer is printed.
PLATE = 2.02
EDGE_CHAMFER = 0.4  # bottom edges, against the elephant foot

# Groove for the steel washers M3 (7 x 0.5 mm) that are glued in above the
# magnets.  It runs all around, so a part fits in any rotation.  Radial ribs carry
# its roof, which is then printed without supports: a rib is one layer of 0.2 mm
# high and four lines wide, all of them bridging the groove the short way.
GROOVE_WIDTH = 9.0
GROOVE_DEPTH = 0.60  # free depth under the ribs
RIB_WIDTH, RIB_HEIGHT, RIB_STEP = 1.6, 0.19, 4.0

# The central tower stands in the plate of relief A on a collar and its pin goes
# on into the 6.3 mm hexagon socket of ring A.  The collar and its seat are
# conical, 45 degrees, so neither of them needs supports.
PIN_DIAMETER, PIN_BELOW_PLATE = 6.0, 3.6
COLLAR_DIAMETER = 7.0
PIN_HOLE, COLLAR_HOLE = 6.4, 7.4
SEAT_DEPTH = 1.0  # from the street to the upper edge of the conical seat

# Test wedge: map angles in degrees, clockwise from twelve o'clock.  It contains
# only whole buildings; the lots it would cut stay empty.
WEDGE = (258.75, 292.5)

# ============================================================================
# MESH
# ============================================================================

CHORD = 0.006  # mm, largest distance of an arc from its chord
SINK = 0.5  # mm, the buildings reach this deep into the plate before the union


@dataclass(frozen=True)
class Lot:
    """One row of the table: a building on its curved lot, in real metres."""

    sector: str
    belt: str
    number: int
    id: int
    shape: str
    height: float
    r0: float
    r1: float
    u0: float
    u1: float
    x: float
    y: float

    @property
    def depth(self) -> float:
        return self.r1 - self.r0

    @property
    def r_mid(self) -> float:
        return (self.r0 + self.r1) / 2.0

    @property
    def u_mid(self) -> float:
        return (self.u0 + self.u1) / 2.0


def load_table(path: Path) -> list[Lot]:
    with open(path, encoding="utf-8-sig", newline="") as stream:
        return [
            Lot(row["sektor"], row["sektor"][0], int(row["sektor"][1:]), int(row["id"]), row["tvar"],
                float(row["vyska_m"]), float(row["r_min_m"]), float(row["r_max_m"]),
                float(row["u_min"]), float(row["u_max"]), float(row["x_m"]), float(row["y_m"]))
            for row in csv.DictReader(stream, delimiter=";")
        ]


def usable_width(belt: str, r: float) -> float:
    """Length of the arc between the two border streets of a sector (m)."""
    return r * (2.0 * math.pi / SECTORS[belt] - 2.0 * math.asin(STREET_HALF / r))


def to_xy(lot: Lot, r, u) -> np.ndarray:
    """Radius (m) and position across the sector (0-1) to model millimetres."""
    r = np.asarray(r, float)
    angle = 2.0 * math.pi / SECTORS[lot.belt]
    street = np.arcsin(STREET_HALF / r)
    theta = (lot.number - 1) * angle + street + np.asarray(u, float) * (angle - 2.0 * street)
    return np.stack([r * np.sin(theta), r * np.cos(theta)], axis=-1) * SCALE


# ============================================================================
# SOLIDS
# ============================================================================

def circle(radius: float, segments: int = 96) -> CrossSection:
    t = np.linspace(0.0, 2.0 * math.pi, segments, endpoint=False)
    return CrossSection([np.stack([radius * np.cos(t), radius * np.sin(t)], axis=-1)])


def turned(*profile: tuple[float, float], segments: int = 720) -> Manifold:
    """Solid of revolution; the profile lists (radius, height) anticlockwise."""
    return CrossSection([np.array(profile)]).revolve(segments)


def ring_between(inner: float, outer: float, bottom: float, top: float) -> Manifold:
    return turned((inner, bottom), (outer, bottom), (outer, top), (inner, top))


def union(solids: list[Manifold]) -> Manifold:
    return Manifold.batch_boolean(solids, OpType.Add)


def raised(section: CrossSection, top_m: float) -> Manifold:
    """Vertical walls from inside the plate up to a height in real metres."""
    return section.extrude(top_m * SCALE + SINK).translate((0.0, 0.0, -SINK))


def arc_steps(lot: Lot, r: float, du: float) -> int:
    angle = du * usable_width(lot.belt, r) / r
    return max(1, math.ceil(angle / (2.0 * math.acos(1.0 - CHORD / (r * SCALE)))))


def patch(lot: Lot, r0: float, r1: float, u0: float, u1: float) -> CrossSection:
    """Curved quadrilateral between two radii and two lines of constant u."""
    n = arc_steps(lot, r1, u1 - u0)
    m = 4 if r1 - r0 > 60.0 else 2
    u = np.linspace(u0, u1, n + 1)
    r = np.linspace(r0, r1, m + 1)[1:-1]
    outline = np.vstack([
        to_xy(lot, np.full(n + 1, r1), u),
        to_xy(lot, r[::-1], np.full(m - 1, u1)),
        to_xy(lot, np.full(n + 1, r0), u[::-1]),
        to_xy(lot, r, np.full(m - 1, u0)),
    ])
    return CrossSection([outline[::-1]])


def part_of(lot: Lot, depth: tuple[float, float], width: tuple[float, float]) -> CrossSection:
    """A part of the lot given by fractions of its depth and of its width."""
    du = lot.u1 - lot.u0
    return patch(lot, lot.r0 + depth[0] * lot.depth, lot.r0 + depth[1] * lot.depth,
                 lot.u0 + width[0] * du, lot.u0 + width[1] * du)


def centred(lot: Lot, depth: float, width: float) -> CrossSection:
    return part_of(lot, (0.5 - depth / 2.0, 0.5 + depth / 2.0), (0.5 - width / 2.0, 0.5 + width / 2.0))


def stage_width(lot: Lot, depth: float, width: float) -> float:
    """Smallest dimension of a centred stage, measured at its narrow end (m)."""
    d = lot.depth * depth
    return min(d, (lot.u1 - lot.u0) * width * usable_width(lot.belt, lot.r_mid - d / 2.0))


def surface(points: np.ndarray, top: np.ndarray, closed: bool = False) -> Manifold:
    """Solid under a grid of points; `closed` joins the last column to the first."""
    rows, cols = top.shape
    count = rows * cols
    flat = points.reshape(-1, 2)
    vertices = np.vstack([np.column_stack([flat, top.reshape(-1)]),
                          np.column_stack([flat, np.full(count, -SINK)])])
    index = np.arange(count).reshape(rows, cols)
    if closed:
        index = np.column_stack([index, index[:, 0]])
    a, b, c, d = index[:-1, :-1], index[1:, :-1], index[1:, 1:], index[:-1, 1:]
    roof = np.concatenate([np.stack(t, -1).reshape(-1, 3) for t in ((a, b, c), (a, c, d))])
    border = [np.stack([index[0, :-1], index[0, 1:]], -1), np.stack([index[-1, 1:], index[-1, :-1]], -1)]
    if not closed:
        border += [np.stack([index[1:, 0], index[:-1, 0]], -1), np.stack([index[:-1, -1], index[1:, -1]], -1)]
    border = np.concatenate(border)
    walls = np.concatenate([np.column_stack([border, border[:, 1] + count]),
                            np.column_stack([border[:, 0], border[:, 1] + count, border[:, 0] + count])])
    faces = np.concatenate([roof, roof[:, ::-1] + count, walls])
    p, q, s = (vertices[faces[:, i]] for i in range(3))
    if np.einsum("ij,ij->i", p, np.cross(q, s)).sum() < 0.0:
        faces = faces[:, ::-1]
    solid = Manifold(Mesh(vertices.astype(np.float32), faces.astype(np.uint32)))
    if solid.status() != Error.NoError or solid.volume() <= 0.0:
        raise ValueError(f"broken roof surface: {solid.status()}")
    return solid


def vault(lot: Lot, r0: float, r1: float, wall: float, ridge: float, tangential: bool) -> Manifold:
    """Vertical walls and a roof with the upper half of an ellipse as section."""
    s = -np.cos(np.linspace(0.0, math.pi, 21))  # -1 .. 1 across the ridge
    z = (wall + (ridge - wall) * np.sqrt(np.clip(1.0 - s * s, 0.0, 1.0))) * SCALE
    if tangential:
        along = np.linspace(lot.u0, lot.u1, arc_steps(lot, r1, lot.u1 - lot.u0) + 1)
        r, u = np.meshgrid((r0 + r1) / 2.0 + s * (r1 - r0) / 2.0, along, indexing="ij")
    else:
        u, r = np.meshgrid(lot.u_mid + s * (lot.u1 - lot.u0) / 2.0, np.linspace(r0, r1, 7), indexing="ij")
    return surface(to_xy(lot, r, u), np.repeat(z[:, None], r.shape[1], axis=1))


def dome(lot: Lot, size: float, base: float, top: float) -> Manifold:
    """Upper half of an ellipsoid on a plan of `size` of both dimensions."""
    rho = np.sin(np.linspace(0.02, math.pi / 2.0, 14))
    phi = np.linspace(0.0, 2.0 * math.pi, 72, endpoint=False)
    q, f = np.meshgrid(rho, phi, indexing="ij")
    points = to_xy(lot, lot.r_mid + lot.depth * size / 2.0 * q * np.cos(f),
                   lot.u_mid + (lot.u1 - lot.u0) * size / 2.0 * q * np.sin(f))
    shell = surface(points, (base + (top - base) * np.sqrt(1.0 - q * q)) * SCALE, closed=True)
    # the grid leaves a pinhole at the very top
    cap = CrossSection.hull_points(points[0]).offset(0.002)
    return shell + raised(cap, top)


def bowl(lot: Lot) -> Manifold:
    """Stadium: stands between two ellipses, sloping down to the open field."""
    width = usable_width(lot.belt, lot.r_mid)
    across = (lot.u1 - lot.u0) * width
    t, phi = np.meshgrid(np.linspace(0.0, 1.0, 5), np.linspace(0.0, 2.0 * math.pi, 120, endpoint=False),
                         indexing="ij")
    radial = ((lot.depth - 100.0) / 2.0 + 50.0 * t) * np.cos(phi)
    tangential = ((across - 100.0) / 2.0 + 50.0 * t) * np.sin(phi)
    # baseball: 40 m behind the home plate (towards the centre), 20 m opposite
    rim = 30.0 - 10.0 * np.cos(phi) if "baseball" in lot.shape else lot.height
    return surface(to_xy(lot, lot.r_mid + radial, lot.u_mid + tangential / width),
                   (10.0 + (rim - 10.0) * t) * SCALE, closed=True)


def tower(lot: Lot) -> list[Manifold]:
    h = lot.height
    crown = 0.26 if (lot.sector, lot.id) in NARROW_CROWN else 0.46
    if stage_width(lot, 0.72, 0.66) < STAGE_MIN:
        return [raised(part_of(lot, (0, 1), (0, 1)), h)]
    podium = raised(part_of(lot, (0, 1), (0, 1)), 0.25 * h)
    if stage_width(lot, 0.50, crown) < STAGE_MIN:
        return [podium, raised(centred(lot, 0.72, 0.66), h)]
    return [podium, raised(centred(lot, 0.72, 0.66), 0.78 * h), raised(centred(lot, 0.50, crown), h)]


def station(lot: Lot) -> list[Manifold]:
    """The railway station, the only building with its own drawing."""
    r0, r1 = lot.r0, lot.r1
    hall_end = r0 + 140.0
    behind = hall_end - 0.5  # 0.01 mm into the hall, so that their walls surely join
    return [
        raised(patch(lot, r0, r1, 0.0, 1.0), 48.0),
        vault(lot, r0, hall_end, 64.0, 96.0, tangential=True),
        raised(patch(lot, behind, r1, 0.0, 0.2), 80.0),
        raised(patch(lot, behind, r1, 0.8, 1.0), 80.0),
        raised(patch(lot, behind, r0 + 340.0, 0.27, 0.73), 160.0),
        raised(patch(lot, r0 + 190.0, r0 + 290.0, 0.34, 0.66), 240.0),
    ]


def castle(lot: Lot) -> list[Manifold]:
    half = 40.0 / usable_width(lot.belt, lot.r_mid)
    return [
        raised(part_of(lot, (0, 1), (0, 1)), 40.0),
        raised(centred(lot, 0.70, 0.55), 160.0),
        raised(patch(lot, lot.r_mid - 25.0, lot.r_mid + 25.0, lot.u_mid - half, lot.u_mid + half), 180.0),
    ]


def building(lot: Lot) -> list[Manifold]:
    """Overlapping solids of one building, by the shape named in the table."""
    h = lot.height
    whole = part_of(lot, (0, 1), (0, 1))
    if lot.shape == "plochá":
        return [raised(whole, h)]
    if lot.shape == "věž":
        return tower(lot)
    if lot.shape == "dvojvěží":
        return [raised(whole, 0.35 * h), raised(part_of(lot, (0.18, 0.82), (0.06, 0.36)), h),
                raised(part_of(lot, (0.18, 0.82), (0.64, 0.94)), h)]
    if lot.shape == "terasy":
        return [raised(whole, 0.5 * h), raised(centred(lot, 0.76, 0.76), 0.75 * h),
                raised(centred(lot, 0.52, 0.52), h)]
    if lot.shape == "schody":  # five terraces, rising away from the centre
        return [raised(part_of(lot, (i / 5.0, 1.0), (0, 1)), h * (i + 1) / 5.0) for i in range(5)]
    if lot.shape == "ústřední hala":
        return [raised(whole, 0.6 * h), raised(centred(lot, 0.60, 0.72), h)]
    if lot.shape == "klenba":  # the ridge follows the longer dimension
        tangential = (lot.u1 - lot.u0) * usable_width(lot.belt, lot.r_mid) >= lot.depth
        return [vault(lot, lot.r0, lot.r1, 0.7 * h, h, tangential)]
    if lot.shape == "kupole":
        return [raised(whole, 0.6 * h), dome(lot, 0.76, 0.6 * h, h)]
    if lot.shape == "zámek":
        return castle(lot)
    if lot.shape == "kruh":
        return [raised(circle(50.0 * SCALE, 64).translate((lot.x * SCALE, lot.y * SCALE)), h)]
    if lot.shape.startswith("ovál"):
        return [bowl(lot)]
    if lot.shape == "nádraží":
        return station(lot)
    raise ValueError(f"{lot.sector}.{lot.id}: unknown shape {lot.shape!r}")


# ============================================================================
# PRINTED PARTS
# ============================================================================

def washer_groove(ring: str) -> Manifold:
    """Cutter of the groove in the bottom face, without the ribs of its roof."""
    middle, half = MAGNET_RADII[ring], GROOVE_WIDTH / 2.0
    under_ribs = -PLATE + GROOVE_DEPTH
    cut = ring_between(middle - half, middle + half, -PLATE - 1.0, under_ribs + RIB_HEIGHT)
    count = 4 * round(2.0 * math.pi * middle / RIB_STEP / 4.0)
    bar = CrossSection.square((GROOVE_WIDTH + 1.0, RIB_WIDTH), True).translate((middle, 0.0))
    ribs = CrossSection.batch_boolean([bar.rotate(360.0 * (i + 0.5) / count) for i in range(count)], OpType.Add)
    return cut - ribs.extrude(RIB_HEIGHT + 0.5).translate((0.0, 0.0, under_ribs))


def river() -> Manifold:
    """Cutter of the river bed, interrupted by the bridges."""
    inner, outer, depth = (v * SCALE for v in RIVER)
    bridges = []
    for i in range(BRIDGES):
        width = BRIDGE_WIDTHS[i % 2] * SCALE
        bar = CrossSection.square((width, outer - inner + 4.0), True).translate((0.0, (inner + outer) / 2.0))
        bridges.append(bar.rotate(-360.0 * i / BRIDGES).extrude(depth + 2.0).translate((0.0, 0.0, -depth - 1.0)))
    return ring_between(inner, outer + 1.0, -depth, 1.0) - union(bridges)


def plate(ring: str) -> Manifold:
    inner, outer = EDGES[ring]
    foot = -PLATE + EDGE_CHAMFER
    if ring == "A":
        inner, wide = PIN_HOLE / 2.0, COLLAR_HOLE / 2.0
        rim = [(wide, 0.0), (wide, -SEAT_DEPTH), (inner, -SEAT_DEPTH - (wide - inner))]
    else:
        rim = [(inner, 0.0)]
    body = turned((inner + EDGE_CHAMFER, -PLATE), (outer - EDGE_CHAMFER, -PLATE), (outer, foot), (outer, 0.0),
                  *rim, (inner, foot))
    if ring == "B":
        body -= river()
    return body - washer_groove(ring)


def relief(ring: str, lots: list[Lot]) -> Manifold:
    solids = [solid for lot in lots if lot.belt in BELTS[ring] for solid in building(lot)]
    if ring == "C":
        solids.append(ring_between(WALL[0] * SCALE, WALL[1] * SCALE, -SINK, WALL[2] * SCALE))
    inner, outer = EDGES[ring]
    return plate(ring) + (union(solids) ^ ring_between(inner, outer, -SINK, 20.0))


def osa() -> Manifold:
    """Central tower: pin, collar level with the street, four round steps."""
    pin, collar = PIN_DIAMETER / 2.0, COLLAR_DIAMETER / 2.0
    bottom = -PLATE - PIN_BELOW_PLATE
    shoulder = -SEAT_DEPTH - (COLLAR_HOLE / 2.0 - collar)  # the collar fits the seat of the plate
    steps, street = [], 0.0
    for radius, top in OSA_STEPS:
        steps += [(radius * SCALE, street), (radius * SCALE, top * SCALE)]
        street = top * SCALE
    return turned((0.0, bottom), (pin - EDGE_CHAMFER, bottom), (pin, bottom + EDGE_CHAMFER),
                  (pin, shoulder - (collar - pin)), (collar, shoulder), (collar, 0.0), *steps, (0.0, street),
                  segments=120)


def wedge() -> Manifold:
    """Everything between the two map angles of the test wedge."""
    t = np.radians(np.linspace(*WEDGE, 40))
    arc = np.stack([np.sin(t), np.cos(t)], axis=-1) * 130.0
    return CrossSection([np.vstack([[0.0, 0.0], arc])[::-1]]).extrude(40.0).translate((0.0, 0.0, -10.0))


def whole_in_wedge(lot: Lot) -> bool:
    """False for the few buildings the wedge would cut into thin slivers."""
    corners = to_xy(lot, np.array([lot.r0, lot.r0, lot.r1, lot.r1]), np.array([lot.u0, lot.u1, lot.u0, lot.u1]))
    angle = np.degrees(np.arctan2(corners[:, 0], corners[:, 1])) % 360.0
    return WEDGE[0] <= angle.min() and angle.max() <= WEDGE[1]


def build_parts(lots: list[Lot]) -> dict[str, Manifold]:
    parts = {f"relief_{ring}": relief(ring, lots) for ring in "ABC"}
    parts["relief_osa"] = osa()
    in_wedge = [lot for lot in lots if whole_in_wedge(lot)]
    for ring in "ABC":
        parts[f"relief_{ring}_test_segment"] = relief(ring, in_wedge) ^ wedge()
    return parts


# ============================================================================
# EXPORT
# ============================================================================

def write_stl(path: Path, solid: Manifold) -> int:
    """Binary STL standing on z = 0.  The same input gives the same bytes."""
    mesh = solid.translate((0.0, 0.0, -solid.bounding_box()[2])).to_mesh()
    corners = np.asarray(mesh.vert_properties, np.float32)[:, :3][np.asarray(mesh.tri_verts)]
    normals = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    length = np.linalg.norm(normals, axis=1, keepdims=True)
    normals = np.divide(normals, length, out=np.zeros_like(normals), where=length > 0.0)
    record = np.zeros(len(corners), dtype=[("normal", "<f4", 3), ("corners", "<f4", (3, 3)), ("attribute", "<u2")])
    record["normal"], record["corners"] = normals, corners
    with open(path, "wb") as stream:
        stream.write(path.stem.encode("ascii").ljust(80, b"\0"))
        stream.write(np.uint32(len(record)).tobytes())
        stream.write(record.tobytes())
    return len(record)


def main() -> None:
    parser = argparse.ArgumentParser(description="Relief města 1 : 50 000 na převodovku: tiskové STL.")
    parser.add_argument("table", type=Path, help="tabulka půdorysů (CSV)")
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[1] / "exports")
    args = parser.parse_args()
    lots = load_table(args.table)
    args.out.mkdir(parents=True, exist_ok=True)
    print(f"{len(lots)} staveb")
    for name, solid in build_parts(lots).items():
        if solid.status() != Error.NoError or len(solid.decompose()) != 1:
            raise SystemExit(f"{name}: není jedno souvislé těleso")
        faces = write_stl(args.out / f"{name}.stl", solid)
        print(f"{name:24s} {solid.volume() / 1000.0:7.2f} cm3  {faces:7d} trojúhelníků")


if __name__ == "__main__":
    main()
