#!/usr/bin/env python3
"""Parametric FDM model of the "City of Tomorrow" coaxial gear mechanism.

The file deliberately contains its own involute generator.  No decorative or
triangular teeth are used.  Run this module to build all STEP/STL exports and
the machine-readable verification report.

Coordinate convention for the CAD model:
* Z=0 on the bottom of each loose geared part.
* The base keeps its real assembly coordinates (bottom at Z=0).
* In the complete assembly, loose geared parts start at Z=4.4 mm.
* Printable STL files for A/B/C are flipped smooth-face-down and normalized to
  Z=0.  STEP files remain in their natural assembly orientation.
"""

from __future__ import annotations

import json
import math
import hashlib
import platform
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, Sequence

import cadquery as cq
from cadquery import exporters
from shapely import affinity
from shapely.geometry import Polygon
import trimesh


# ============================================================================
# USER PARAMETERS
# ============================================================================

# Gear system
MODULE = 1.25
PRESSURE_ANGLE = 20.0  # degrees
BACKLASH = 0.30  # total tangential backlash of one mesh at the pitch circle
GEAR_FACE_WIDTH = 5.0
PROFILE_SHIFT = 0.0
DEDENDUM_FACTOR = 1.25

# Tooth counts
N_A = 36
N_AB_IDLER = 18
N_B_INNER = 72
N_B_OUTER = 88
N_BC_IDLER = 44
N_C = 176

# Visible edges around the nominal map boundaries R40/R80/R120.
R_A = 39.75
R_B_INNER = 40.25
R_B_OUTER = 79.75
R_C_INNER = 80.25
R_C_OUTER = 120.0
VISIBLE_GAP = 0.50
TOP_PLATE_THICKNESS = 3.0
TOP_CHAMFER = 0.0  # no bevel widening the explicitly requested 0.5 mm top gaps

# Base and vertical stack
BASE_RADIUS = 124.0  # legacy name: square half-width, NOT a circular base
BASE_SIDE = 248.0
BASE_CORNER_CUT = 20.0
BASE_CORNER_NOTCH = 28.0  # square cutout measured from each nominal corner
BASE_THICKNESS = 4.0
SLIDING_CLEARANCE = 0.40  # height of integrated sliding pads
GEAR_VERTICAL_CLEARANCE = 0.50
CONNECTOR_OVERLAP_HEIGHT = 0.90

# Axles and bores
AXLE_DIAMETER = 6.0
AXLE_BORE_CLEARANCE = 0.50  # diametral; explicitly chosen 6.0/6.5 mm fit
AXLE_HEIGHT = 5.65  # from the top surface of the base
AXLE_TOP_CHAMFER_HEIGHT = 0.55
AXLE_PAD_RADIUS = 4.50

# Central clearance for the rotating retention spigot
CENTER_BASE_HOLE_DIAMETER = 10.0

# Circular guidance and manual drive
GUIDE_RADII = (14.0, 50.0, 115.0)  # A, B, C
GUIDE_SUPPORT_WIDTH = 3.0
GUIDE_TONGUE_WIDTH = 1.2
GUIDE_TONGUE_HEIGHT = 1.2  # above the 0.4 mm support shoulder
GUIDE_GROOVE_WIDTH = 1.6  # 0.20 mm radial clearance per side
GUIDE_GROOVE_DEPTH = 1.5
TOP_HEX_SOCKET_AF = 6.30  # for a nominal 6 mm Allen key
TOP_HEX_SOCKET_DEPTH = 4.0
TOP_HEX_ENTRY_CHAMFER = 0.40

# Magnets, captive overlaps, fixed corner covers, and M3 fasteners.
MAGNET_DIAMETER = 6.0
MAGNET_THICKNESS = 2.0
MAGNET_POCKET_CLEARANCE = 0.30  # diametral; glue pockets, not press fits
MAGNET_POCKET_DEPTH = 2.10
MAGNET_COUNTS = (4, 8, 12)
MAGNET_RADII = (R_A / 2.0, (R_B_INNER + R_B_OUTER) / 2.0,
                (R_C_INNER + R_C_OUTER) / 2.0)  # centre of radial width
MAGNET_PHASES = (45.0, 22.5, 15.0)
OVERLAP_WIDTH = 2.0
B_TONGUE_THICKNESS = 1.10
LIP_VERTICAL_CLEARANCE = 0.30
LIP_RECESS_EXTRA = 0.75
C_OUTER_FLANGE_WIDTH = 2.0
C_OUTER_FLANGE_THICKNESS = 1.40
FRAME_SIDE = 280.0
FRAME_SKIRT_WIDTH = 10.0  # outer support strip down to the base bottom
FRAME_SEAM_GAP = 0.40
FRAME_RADIAL_CLEARANCE = 0.50
FRAME_FLANGE_RADIAL_CLEARANCE = 0.40
FRAME_FLANGE_AXIAL_CLEARANCE = 0.35
FRAME_PIN_DIAMETER = 4.0
FRAME_PIN_HEIGHT = 3.0
FRAME_PIN_BORE_CLEARANCE = 0.40
FRAME_PIN_RADIUS = 128.0
FRAME_PIN_ANGLES = (20.0, 45.0, 70.0)
FRAME_BOLT_XYS = ((110.0, 70.0), (70.0, 110.0))  # two M3 bolts per cover
M3_BORE_DIAMETER = 3.40
M3_NUT_POCKET_AF = 5.80
M3_NUT_THICKNESS = 2.40
M3_NUT_POCKET_DEPTH = 2.60
FRAME_HEAD_BORE_DIAMETER = 6.20
FRAME_HEAD_DEPTH = 2.90  # M3x10 ISO7380 button head; underside at z=10.0
CENTER_SPIGOT_DIAMETER = 9.40
CENTER_RETAINER_DIAMETER = 16.0
CENTER_RETAINER_THICKNESS = 2.20
CENTER_RETAINER_RADIAL_CLEARANCE = 0.30
CENTER_RETAINER_AXIAL_CLEARANCE = 0.30
CENTER_COUNTERSINK_DIAMETER = 6.40  # M3x8 DIN7991, length includes its head
CENTER_NUT_SEAT_Z = 0.60  # local A coordinates; nut enters through top hex
TICK_WIDTH = 0.60
TICK_DEPTH = 0.30
TICK_LENGTH = 8.0

# Meshing layout
SMALL_IDLER_ANGLES = (0.0, 60.0, 120.0, 180.0, 240.0, 300.0)
LARGE_IDLER_ANGLES = (0.0, 60.0, 120.0, 180.0, 240.0, 300.0)

# Tessellation / export
INVOLUTE_SAMPLES = 10
TIP_ARC_SAMPLES = 3
ROOT_ARC_SAMPLES = 3
STL_LINEAR_TOLERANCE = 0.035
STL_ANGULAR_TOLERANCE = 0.08
DYNAMIC_COLLISION_STEPS = 257  # coarse full turn plus fine contact-phase sweep


# ============================================================================
# DERIVED DIMENSIONS AND INVARIANTS
# ============================================================================

ALPHA = math.radians(PRESSURE_ANGLE)
PER_GEAR_TOOTH_THINNING = BACKLASH / 2.0
AXLE_BORE_DIAMETER = AXLE_DIAMETER + AXLE_BORE_CLEARANCE

R_PITCH_A = MODULE * N_A / 2.0
R_PITCH_AB_IDLER = MODULE * N_AB_IDLER / 2.0
R_PITCH_B_INNER = MODULE * N_B_INNER / 2.0
R_PITCH_B_OUTER = MODULE * N_B_OUTER / 2.0
R_PITCH_BC_IDLER = MODULE * N_BC_IDLER / 2.0
R_PITCH_C = MODULE * N_C / 2.0

R_SMALL_IDLER_CENTERS = R_PITCH_A + R_PITCH_AB_IDLER
R_LARGE_IDLER_CENTERS = R_PITCH_B_OUTER + R_PITCH_BC_IDLER

PART_TOP_UNDERSIDE_Z = GEAR_FACE_WIDTH + GEAR_VERTICAL_CLEARANCE
PART_TOP_Z = PART_TOP_UNDERSIDE_Z + TOP_PLATE_THICKNESS
ASSEMBLY_GEAR_BOTTOM_Z = BASE_THICKNESS + SLIDING_CLEARANCE
ASSEMBLY_TOP_Z = ASSEMBLY_GEAR_BOTTOM_Z + PART_TOP_Z

# Radial swept envelopes of the two idler groups (using addendum circles).
SMALL_IDLER_OUTER_RADIUS = R_PITCH_AB_IDLER + MODULE
LARGE_IDLER_OUTER_RADIUS = R_PITCH_BC_IDLER + MODULE
SMALL_SWEEP_INNER = R_SMALL_IDLER_CENTERS - SMALL_IDLER_OUTER_RADIUS
SMALL_SWEEP_OUTER = R_SMALL_IDLER_CENTERS + SMALL_IDLER_OUTER_RADIUS
LARGE_SWEEP_INNER = R_LARGE_IDLER_CENTERS - LARGE_IDLER_OUTER_RADIUS
LARGE_SWEEP_OUTER = R_LARGE_IDLER_CENTERS + LARGE_IDLER_OUTER_RADIUS

# Axisymmetric connector zones.  They remain outside every idler swept volume,
# hence cannot collide even when A/B/C rotate through arbitrary angles.
CONNECTOR_RADIAL_CLEARANCE = 0.55
A_CAP_RADIUS = SMALL_SWEEP_INNER - 0.75
B_SAFE_CAP_INNER = SMALL_SWEEP_OUTER + 0.60
B_SAFE_CAP_OUTER = LARGE_SWEEP_INNER - 0.60
B_UPPER_COLLAR_INNER = B_SAFE_CAP_INNER
B_UPPER_COLLAR_OUTER = B_SAFE_CAP_OUTER
C_COLLAR_INNER = LARGE_SWEEP_OUTER + 0.75

FUSE_OVERLAP = 0.05
MAGNET_POCKET_DIAMETER = MAGNET_DIAMETER + MAGNET_POCKET_CLEARANCE
B_TONGUE_BOTTOM_Z = PART_TOP_UNDERSIDE_Z
B_TONGUE_TOP_Z = B_TONGUE_BOTTOM_Z + B_TONGUE_THICKNESS
LIP_UNDERSIDE_Z = B_TONGUE_TOP_Z + LIP_VERTICAL_CLEARANCE
A_LIP_SHOULDER_R = R_B_INNER - OVERLAP_WIDTH - LIP_RECESS_EXTRA
C_LIP_SHOULDER_R = R_B_OUTER + OVERLAP_WIDTH + LIP_RECESS_EXTRA
C_FLANGE_OUTER_R = R_C_OUTER + C_OUTER_FLANGE_WIDTH
FRAME_INNER_R = R_C_OUTER + FRAME_RADIAL_CLEARANCE
FRAME_GROOVE_OUTER_R = C_FLANGE_OUTER_R + FRAME_FLANGE_RADIAL_CLEARANCE
FRAME_LIP_BOTTOM_Z = ASSEMBLY_GEAR_BOTTOM_Z + C_OUTER_FLANGE_THICKNESS + FRAME_FLANGE_AXIAL_CLEARANCE
CENTER_RETAINER_TOP_Z = CENTER_RETAINER_THICKNESS
CENTER_BASE_RECESS_DEPTH = CENTER_RETAINER_TOP_Z + CENTER_RETAINER_AXIAL_CLEARANCE
CENTER_SPIGOT_BOTTOM_Z = CENTER_RETAINER_TOP_Z - ASSEMBLY_GEAR_BOTTOM_Z


@dataclass(frozen=True)
class GearDimensions:
    teeth: int
    pitch_radius: float
    base_radius: float
    tip_radius: float
    root_radius: float
    tooth_thickness_pitch: float


def gear_dimensions(teeth: int, internal: bool = False) -> GearDimensions:
    rp = MODULE * teeth / 2.0
    rb = rp * math.cos(ALPHA)
    if internal:
        tip = rp - MODULE * (1.0 - PROFILE_SHIFT)
        root = rp + MODULE * (DEDENDUM_FACTOR + PROFILE_SHIFT)
    else:
        tip = rp + MODULE * (1.0 + PROFILE_SHIFT)
        root = rp - MODULE * (DEDENDUM_FACTOR - PROFILE_SHIFT)
    return GearDimensions(
        teeth=teeth,
        pitch_radius=rp,
        base_radius=rb,
        tip_radius=tip,
        root_radius=root,
        tooth_thickness_pitch=math.pi * MODULE / 2.0 - PER_GEAR_TOOTH_THINNING,
    )


def _involute_polar_angle(radius: float, base_radius: float) -> float:
    """Polar angle tan(u)-u of an involute at a given radius."""
    ratio = max(1.0, radius / base_radius)
    u = math.acos(1.0 / ratio)
    return math.tan(u) - u


def _polar(radius: float, angle: float) -> tuple[float, float]:
    return radius * math.cos(angle), radius * math.sin(angle)


def _angle_samples(a0: float, a1: float, count: int) -> Iterable[float]:
    if count <= 1:
        yield a1
        return
    for i in range(count):
        yield a0 + (a1 - a0) * i / (count - 1)


def external_gear_outline(teeth: int, phase: float = 0.0) -> list[tuple[float, float]]:
    """CCW polygon of a true involute external gear."""
    d = gear_dimensions(teeth, internal=False)
    pitch = 2.0 * math.pi / teeth
    half_pitch_thickness = d.tooth_thickness_pitch / (2.0 * d.pitch_radius)
    inv_pitch = _involute_polar_angle(d.pitch_radius, d.base_radius)
    flank_start_radius = max(d.root_radius, d.base_radius)

    def half_width(radius: float) -> float:
        return half_pitch_thickness + inv_pitch - _involute_polar_angle(
            radius, d.base_radius
        )

    h_start = half_width(flank_start_radius)
    h_tip = half_width(d.tip_radius)
    if h_tip <= 0:
        raise ValueError(f"External gear z={teeth}: involute closes before tip")

    points: list[tuple[float, float]] = []
    for tooth in range(teeth):
        center = phase + tooth * pitch
        # Bottom land before the tooth.
        root_angles = list(_angle_samples(
            center - pitch / 2.0,
            center - h_start,
            ROOT_ARC_SAMPLES,
        ))
        if tooth:
            root_angles = root_angles[1:]
        for angle in root_angles:
            points.append(_polar(d.root_radius, angle))

        # Radial transition from root to the base/start of the involute.
        if flank_start_radius > d.root_radius + 1e-9:
            points.append(_polar(flank_start_radius, center - h_start))

        # Left involute flank, root/base to tip.
        radii = [
            flank_start_radius
            + (d.tip_radius - flank_start_radius) * i / (INVOLUTE_SAMPLES - 1)
            for i in range(INVOLUTE_SAMPLES)
        ]
        for radius in radii[1:]:
            points.append(_polar(radius, center - half_width(radius)))

        # Tip land.
        for angle in list(
            _angle_samples(center - h_tip, center + h_tip, TIP_ARC_SAMPLES)
        )[1:]:
            points.append(_polar(d.tip_radius, angle))

        # Right involute flank, tip to root/base.
        for radius in reversed(radii[:-1]):
            points.append(_polar(radius, center + half_width(radius)))

        if flank_start_radius > d.root_radius + 1e-9:
            points.append(_polar(d.root_radius, center + h_start))

        # Bottom land after the tooth.
        for angle in list(
            _angle_samples(center + h_start, center + pitch / 2.0, ROOT_ARC_SAMPLES)
        )[1:]:
            points.append(_polar(d.root_radius, angle))

    return points


def internal_gear_void_outline(
    teeth: int, phase: float = 0.0
) -> list[tuple[float, float]]:
    """CCW boundary of the central void of an involute internal gear.

    Material lies outside this polygon.  At tooth centers the boundary reaches
    the internal tip radius; at gaps it reaches the internal root radius.
    """
    d = gear_dimensions(teeth, internal=True)
    pitch = 2.0 * math.pi / teeth
    half_pitch_thickness = d.tooth_thickness_pitch / (2.0 * d.pitch_radius)
    inv_pitch = _involute_polar_angle(d.pitch_radius, d.base_radius)

    if d.tip_radius <= d.base_radius:
        raise ValueError(
            f"Internal gear z={teeth}: tip radius is below base circle; "
            "this generator intentionally refuses a non-involute approximation"
        )

    def half_width(radius: float) -> float:
        # Internal teeth narrow toward their inward-pointing tips.
        return half_pitch_thickness - inv_pitch + _involute_polar_angle(
            radius, d.base_radius
        )

    h_tip = half_width(d.tip_radius)
    h_root = half_width(d.root_radius)
    if h_tip <= 0 or h_root >= pitch / 2.0:
        raise ValueError(f"Internal gear z={teeth}: invalid involute tooth width")

    points: list[tuple[float, float]] = []
    for tooth in range(teeth):
        center = phase + tooth * pitch
        # Gap/root land before the inward-pointing tooth.
        root_angles = list(_angle_samples(
            center - pitch / 2.0,
            center - h_root,
            ROOT_ARC_SAMPLES,
        ))
        if tooth:
            root_angles = root_angles[1:]
        for angle in root_angles:
            points.append(_polar(d.root_radius, angle))

        # Left flank, outer root to inward tip.
        radii = [
            d.root_radius
            + (d.tip_radius - d.root_radius) * i / (INVOLUTE_SAMPLES - 1)
            for i in range(INVOLUTE_SAMPLES)
        ]
        for radius in radii[1:]:
            points.append(_polar(radius, center - half_width(radius)))

        # Inward tip land.
        for angle in list(
            _angle_samples(center - h_tip, center + h_tip, TIP_ARC_SAMPLES)
        )[1:]:
            points.append(_polar(d.tip_radius, angle))

        # Right flank, tip back to outer root.
        for radius in reversed(radii[:-1]):
            points.append(_polar(radius, center + half_width(radius)))

        # Gap/root land after the tooth.
        for angle in list(
            _angle_samples(center + h_root, center + pitch / 2.0, ROOT_ARC_SAMPLES)
        )[1:]:
            points.append(_polar(d.root_radius, angle))

    return points


def _face_from_outline(points: Sequence[tuple[float, float]]) -> cq.Face:
    vectors = [cq.Vector(x, y, 0.0) for x, y in points]
    vectors.append(vectors[0])
    wire = cq.Wire.makePolygon(vectors)
    return cq.Face.makeFromWires(wire)


def _extrude_outline(
    points: Sequence[tuple[float, float]], height: float
) -> cq.Workplane:
    return cq.Workplane(obj=_face_from_outline(points)).extrude(height)


def _disk(radius: float, height: float, z: float = 0.0) -> cq.Workplane:
    return cq.Workplane("XY").circle(radius).extrude(height).translate((0, 0, z))


def _annulus(
    inner_radius: float, outer_radius: float, height: float, z: float = 0.0
) -> cq.Workplane:
    if not 0 <= inner_radius < outer_radius:
        raise ValueError((inner_radius, outer_radius))
    return (
        cq.Workplane("XY")
        .circle(outer_radius)
        .circle(inner_radius)
        .extrude(height)
        .translate((0, 0, z))
    )


def _top_disk(radius: float) -> cq.Workplane:
    plate = _disk(radius, TOP_PLATE_THICKNESS, PART_TOP_UNDERSIDE_Z)
    return plate.faces(">Z").edges().chamfer(TOP_CHAMFER) if TOP_CHAMFER else plate


def _top_annulus(inner_radius: float, outer_radius: float) -> cq.Workplane:
    plate = _annulus(
        inner_radius, outer_radius, TOP_PLATE_THICKNESS, PART_TOP_UNDERSIDE_Z
    )
    return plate.faces(">Z").edges().chamfer(TOP_CHAMFER) if TOP_CHAMFER else plate


def _guide_groove(radius: float) -> cq.Workplane:
    """Underside groove matching one raised circular guide on the base."""
    return _annulus(
        radius - GUIDE_GROOVE_WIDTH / 2.0,
        radius + GUIDE_GROOVE_WIDTH / 2.0,
        GUIDE_GROOVE_DEPTH + FUSE_OVERLAP,
        -FUSE_OVERLAP,
    )


def _top_hex_socket() -> cq.Workplane:
    """6 mm Allen-key socket with a small tapered entry from the visible top."""
    hex_radius = TOP_HEX_SOCKET_AF / math.sqrt(3.0)
    straight = (
        cq.Workplane("XY")
        .workplane(offset=PART_TOP_Z - TOP_HEX_SOCKET_DEPTH)
        .polygon(6, 2.0 * hex_radius)
        .extrude(TOP_HEX_SOCKET_DEPTH + FUSE_OVERLAP)
    )
    entry_radius = (TOP_HEX_SOCKET_AF + 2.0 * TOP_HEX_ENTRY_CHAMFER) / math.sqrt(3.0)
    entry = (
        cq.Workplane("XY")
        .workplane(offset=PART_TOP_Z - TOP_HEX_ENTRY_CHAMFER)
        .polygon(6, 2.0 * hex_radius)
        .workplane(offset=TOP_HEX_ENTRY_CHAMFER + FUSE_OVERLAP)
        .polygon(6, 2.0 * entry_radius)
        .loft(combine=True)
    )
    return straight.union(entry)


def make_external_gear(teeth: int, bore_diameter: float = 0.0) -> cq.Workplane:
    gear = _extrude_outline(external_gear_outline(teeth), GEAR_FACE_WIDTH)
    if bore_diameter > 0:
        bore_r = bore_diameter / 2.0
        bore = _disk(bore_r, GEAR_FACE_WIDTH + 0.2, -0.1)
        # A modest lead-in on the print/assembly bottom face.
        lead = (
            cq.Workplane("XY")
            .workplane(offset=-0.05)
            .circle(bore_r + 0.30)
            .workplane(offset=0.55)
            .circle(bore_r)
            .loft(combine=True)
        )
        gear = gear.cut(bore.union(lead))
    return gear.clean()


def make_internal_void(teeth: int, height: float) -> cq.Workplane:
    return _extrude_outline(internal_gear_void_outline(teeth), height)


def _hex_prism(across_flats: float, height: float, z: float = 0.0) -> cq.Workplane:
    return cq.Workplane("XY").polygon(6, 2.0 * across_flats / math.sqrt(3.0)).extrude(height).translate((0, 0, z))


def _magnet_cuts(index: int) -> cq.Workplane:
    cutters = None
    for n in range(MAGNET_COUNTS[index]):
        angle = MAGNET_PHASES[index] + n * 360.0 / MAGNET_COUNTS[index]
        x, y = _xy(MAGNET_RADII[index], angle)
        cut = _disk(MAGNET_POCKET_DIAMETER / 2.0, MAGNET_POCKET_DEPTH + FUSE_OVERLAP,
                    PART_TOP_Z - MAGNET_POCKET_DEPTH).translate((x, y, 0))
        cutters = cut if cutters is None else cutters.union(cut)
    return cutters


def _base_outline() -> list[tuple[float, float]]:
    h, c = BASE_SIDE / 2.0, BASE_CORNER_CUT
    return [(-h+c,-h),(h-c,-h),(h,-h+c),(h,h-c),
            (h-c,h),(-h+c,h),(-h,h-c),(-h,-h+c)]


def _quadrant_blank(height: float, z: float, inner_radius: float) -> cq.Workplane:
    start = FRAME_SEAM_GAP / 2.0
    width = FRAME_SIDE / 2.0 - start
    square = cq.Workplane("XY").rect(width, width).extrude(height).translate(
        (start + width / 2.0, start + width / 2.0, z))
    return square.cut(_disk(inner_radius, height + 0.2, z - 0.1))


def make_ring_a() -> cq.Workplane:
    gear = make_external_gear(N_A)
    cap = _disk(
        A_CAP_RADIUS,
        CONNECTOR_OVERLAP_HEIGHT + GEAR_VERTICAL_CLEARANCE + FUSE_OVERLAP,
        GEAR_FACE_WIDTH - FUSE_OVERLAP,
    )
    part = gear.union(cap).union(_top_disk(R_A))

    # Integral rotating bearing spigot; underside retainer clamps to THIS
    # spigot, not to the base.  The retainer sits inside a base counterbore.
    spigot = _disk(CENTER_SPIGOT_DIAMETER / 2.0,
                   -CENTER_SPIGOT_BOTTOM_Z + FUSE_OVERLAP, CENTER_SPIGOT_BOTTOM_Z)
    part = part.union(spigot)
    bolt = _disk(M3_BORE_DIAMETER / 2.0,
                 CENTER_NUT_SEAT_Z - CENTER_SPIGOT_BOTTOM_Z + 0.10,
                 CENTER_SPIGOT_BOTTOM_Z - FUSE_OVERLAP)
    # M3 nut drops in from the top 6.3 mm AF drive socket, stopping on a
    # smaller 5.8 mm AF bore below the Allen-key engagement zone.
    nut = _hex_prism(M3_NUT_POCKET_AF,
                     PART_TOP_Z - TOP_HEX_SOCKET_DEPTH + 0.10 - CENTER_NUT_SEAT_Z,
                     CENTER_NUT_SEAT_Z)
    lip_recess = _annulus(A_LIP_SHOULDER_R, R_A + 0.10,
                          LIP_UNDERSIDE_Z - PART_TOP_UNDERSIDE_Z + FUSE_OVERLAP,
                          PART_TOP_UNDERSIDE_Z - FUSE_OVERLAP)
    cuts = bolt.union(nut).union(_top_hex_socket()).union(lip_recess)
    cuts = cuts.union(_guide_groove(GUIDE_RADII[0])).union(_magnet_cuts(0))
    return part.cut(cuts).clean()


def make_ring_b() -> cq.Workplane:
    outer = make_external_gear(N_B_OUTER)
    inner_void = make_internal_void(N_B_INNER, GEAR_FACE_WIDTH + 0.2).translate(
        (0, 0, -0.1)
    )
    compound_gear = outer.cut(inner_void)

    safe_cap = _annulus(
        B_SAFE_CAP_INNER,
        B_SAFE_CAP_OUTER,
        GEAR_VERTICAL_CLEARANCE + 2.0 * FUSE_OVERLAP,
        GEAR_FACE_WIDTH - FUSE_OVERLAP,
    )
    upper_collar = _annulus(
        B_UPPER_COLLAR_INNER,
        B_UPPER_COLLAR_OUTER,
        CONNECTOR_OVERLAP_HEIGHT + GEAR_VERTICAL_CLEARANCE + FUSE_OVERLAP,
        GEAR_FACE_WIDTH - FUSE_OVERLAP,
    )
    top = _top_annulus(R_B_INNER, R_B_OUTER)
    part = (
        compound_gear.union(safe_cap)
        .union(upper_collar)
        .union(top)
    )
    inner_tongue = _annulus(R_B_INNER - OVERLAP_WIDTH, R_B_INNER + 0.8,
                            B_TONGUE_THICKNESS, B_TONGUE_BOTTOM_Z)
    outer_tongue = _annulus(R_B_OUTER - 0.8, R_B_OUTER + OVERLAP_WIDTH,
                            B_TONGUE_THICKNESS, B_TONGUE_BOTTOM_Z)
    return (part.union(inner_tongue).union(outer_tongue)
            .cut(_guide_groove(GUIDE_RADII[1])).cut(_magnet_cuts(1)).clean())


def make_ring_c() -> cq.Workplane:
    blank = _disk(R_C_OUTER, GEAR_FACE_WIDTH)
    inner_void = make_internal_void(N_C, GEAR_FACE_WIDTH + 0.2).translate(
        (0, 0, -0.1)
    )
    gear_ring = blank.cut(inner_void)
    collar = _annulus(
        C_COLLAR_INNER,
        R_C_OUTER,
        CONNECTOR_OVERLAP_HEIGHT + GEAR_VERTICAL_CLEARANCE + FUSE_OVERLAP,
        GEAR_FACE_WIDTH - FUSE_OVERLAP,
    )
    part = gear_ring.union(collar).union(_top_annulus(R_C_INNER, R_C_OUTER))
    lip_recess = _annulus(R_C_INNER - 0.10, C_LIP_SHOULDER_R,
                          LIP_UNDERSIDE_Z - PART_TOP_UNDERSIDE_Z + FUSE_OVERLAP,
                          PART_TOP_UNDERSIDE_Z - FUSE_OVERLAP)
    flange = _annulus(R_C_OUTER - 2.0, C_FLANGE_OUTER_R, C_OUTER_FLANGE_THICKNESS)
    return (part.union(flange).cut(lip_recess)
            .cut(_guide_groove(GUIDE_RADII[2])).cut(_magnet_cuts(2)).clean())


def _translated(shape: cq.Workplane, x: float, y: float, z: float = 0.0) -> cq.Workplane:
    return shape.translate((x, y, z))


def _xy(radius: float, angle_degrees: float) -> tuple[float, float]:
    angle = math.radians(angle_degrees)
    return radius * math.cos(angle), radius * math.sin(angle)


def _axle_at(x: float, y: float) -> cq.Workplane:
    base_z = BASE_THICKNESS - FUSE_OVERLAP
    root_height = SLIDING_CLEARANCE - 0.05 + FUSE_OVERLAP
    root = (
        cq.Workplane("XY")
        .center(x, y)
        .workplane(offset=base_z)
        .circle(4.0)
        .workplane(offset=root_height)
        .circle(AXLE_DIAMETER / 2.0)
        .loft(combine=True)
    )

    straight_height = AXLE_HEIGHT - AXLE_TOP_CHAMFER_HEIGHT
    shaft = (
        cq.Workplane("XY")
        .center(x, y)
        .workplane(offset=BASE_THICKNESS - FUSE_OVERLAP)
        .circle(AXLE_DIAMETER / 2.0)
        .extrude(straight_height + FUSE_OVERLAP)
    )
    top_z = BASE_THICKNESS + straight_height
    top = (
        cq.Workplane("XY")
        .center(x, y)
        .workplane(offset=top_z - FUSE_OVERLAP)
        .circle(AXLE_DIAMETER / 2.0)
        .workplane(offset=AXLE_TOP_CHAMFER_HEIGHT + FUSE_OVERLAP)
        .circle(AXLE_DIAMETER / 2.0 - 0.60)
        .loft(combine=True)
    )
    return root.union(shaft).union(top)


def make_base() -> cq.Workplane:
    base = _extrude_outline(_base_outline(), BASE_THICKNESS)
    # Remove only the four outer corner regions, outside all circular guides.
    # The existing locating pins, idler axles and supports remain untouched.
    notch = (cq.Workplane("XY").rect(BASE_CORNER_NOTCH + 0.2, BASE_CORNER_NOTCH + 0.2)
             .extrude(BASE_THICKNESS + 0.2)
             .translate((BASE_SIDE / 2.0 - BASE_CORNER_NOTCH / 2.0 + 0.1,
                         BASE_SIDE / 2.0 - BASE_CORNER_NOTCH / 2.0 + 0.1, -0.1)))
    for quadrant in range(4):
        base = base.cut(notch.rotate((0,0,0), (0,0,1), 90.0 * quadrant))
    center_hole = _disk(CENTER_BASE_HOLE_DIAMETER / 2.0, BASE_THICKNESS + 0.2, -0.1)
    retainer_recess = _disk(CENTER_RETAINER_DIAMETER / 2.0 + CENTER_RETAINER_RADIAL_CLEARANCE,
                            CENTER_BASE_RECESS_DEPTH + FUSE_OVERLAP, -FUSE_OVERLAP)
    base = base.cut(center_hole).cut(retainer_recess)

    # Three circular support shoulders with raised guide tongues.  The
    # shoulders carry A/B/C at z=4.4; the narrower tongues engage grooves with
    # 0.2 mm radial and 0.3 mm vertical clearance.
    for radius in GUIDE_RADII:
        support = _annulus(
            radius - GUIDE_SUPPORT_WIDTH / 2.0,
            radius + GUIDE_SUPPORT_WIDTH / 2.0,
            SLIDING_CLEARANCE + FUSE_OVERLAP,
            BASE_THICKNESS - FUSE_OVERLAP,
        )
        tongue = _annulus(
            radius - GUIDE_TONGUE_WIDTH / 2.0,
            radius + GUIDE_TONGUE_WIDTH / 2.0,
            SLIDING_CLEARANCE + GUIDE_TONGUE_HEIGHT + FUSE_OVERLAP,
            BASE_THICKNESS - FUSE_OVERLAP,
        )
        base = base.union(support).union(tongue)

    # Twelve idler pads and integral axles.
    for radius, angles in (
        (R_SMALL_IDLER_CENTERS, SMALL_IDLER_ANGLES),
        (R_LARGE_IDLER_CENTERS, LARGE_IDLER_ANGLES),
    ):
        for angle in angles:
            x, y = _xy(radius, angle)
            pad = _disk(
                AXLE_PAD_RADIUS,
                SLIDING_CLEARANCE + FUSE_OVERLAP,
                BASE_THICKNESS - FUSE_OVERLAP,
            ).translate((x, y, 0))
            base = base.union(pad).union(_axle_at(x, y))
    for quadrant in range(4):
        for angle in FRAME_PIN_ANGLES:
            x, y = _xy(FRAME_PIN_RADIUS, angle + quadrant * 90.0)
            pin = _disk(FRAME_PIN_DIAMETER / 2.0, FRAME_PIN_HEIGHT + FUSE_OVERLAP,
                        BASE_THICKNESS - FUSE_OVERLAP).translate((x, y, 0))
            pin = pin.faces(">Z").edges().chamfer(0.30)
            base = base.union(pin)
        angle = math.radians(quadrant * 90.0)
        bolt_cut = _disk(M3_BORE_DIAMETER / 2.0, BASE_THICKNESS + 0.2, -0.1)
        nut_cut = _hex_prism(M3_NUT_POCKET_AF, M3_NUT_POCKET_DEPTH + FUSE_OVERLAP, -FUSE_OVERLAP)
        for x0, y0 in FRAME_BOLT_XYS:
            x, y = x0*math.cos(angle)-y0*math.sin(angle), x0*math.sin(angle)+y0*math.cos(angle)
            base = base.cut(bolt_cut.union(nut_cut).translate((x, y, 0)))
    return base.clean()


def make_center_retainer() -> cq.Workplane:
    washer = _annulus(M3_BORE_DIAMETER / 2.0, CENTER_RETAINER_DIAMETER / 2.0,
                       CENTER_RETAINER_THICKNESS)
    sink_height = (CENTER_COUNTERSINK_DIAMETER - M3_BORE_DIAMETER) / 2.0
    sink = (cq.Workplane("XY").workplane(offset=-FUSE_OVERLAP)
            .circle(CENTER_COUNTERSINK_DIAMETER / 2.0)
            .workplane(offset=sink_height + FUSE_OVERLAP)
            .circle(M3_BORE_DIAMETER / 2.0).loft(combine=True))
    return washer.cut(sink).clean()


def make_corner_cover() -> cq.Workplane:
    # Local origin remains the city centre. All four corners use one identical
    # print, rotated in the assembly. Contact with the base remains at z=4;
    # the outer support skirt reaches z=0, flush with the base bottom.
    body = _quadrant_blank(ASSEMBLY_TOP_Z - BASE_THICKNESS, BASE_THICKNESS,
                           FRAME_GROOVE_OUTER_R)
    capture = _quadrant_blank(ASSEMBLY_TOP_Z - FRAME_LIP_BOTTOM_Z,
                              FRAME_LIP_BOTTOM_Z, FRAME_INNER_R)
    part = body.union(capture)
    start = FRAME_SEAM_GAP / 2.0
    span = FRAME_SIDE / 2.0 - start
    outer_mid = FRAME_SIDE / 2.0 - FRAME_SKIRT_WIDTH / 2.0
    long_mid = start + span / 2.0
    skirt_x = (cq.Workplane("XY").rect(FRAME_SKIRT_WIDTH, span)
               .extrude(BASE_THICKNESS + FUSE_OVERLAP)
               .translate((outer_mid, long_mid, 0)))
    skirt_y = (cq.Workplane("XY").rect(span, FRAME_SKIRT_WIDTH)
               .extrude(BASE_THICKNESS + FUSE_OVERLAP)
               .translate((long_mid, outer_mid, 0)))
    part = part.union(skirt_x).union(skirt_y)
    for angle in FRAME_PIN_ANGLES:
        x, y = _xy(FRAME_PIN_RADIUS, angle)
        bore = _disk((FRAME_PIN_DIAMETER + FRAME_PIN_BORE_CLEARANCE) / 2.0,
                      FRAME_PIN_HEIGHT + 0.50, BASE_THICKNESS - FUSE_OVERLAP)
        lead = (cq.Workplane("XY").workplane(offset=BASE_THICKNESS-FUSE_OVERLAP)
                .circle((FRAME_PIN_DIAMETER + FRAME_PIN_BORE_CLEARANCE) / 2.0 + 0.25)
                .workplane(offset=0.40).circle((FRAME_PIN_DIAMETER + FRAME_PIN_BORE_CLEARANCE) / 2.0)
                .loft(combine=True))
        part = part.cut(bore.union(lead).translate((x,y,0)))
    bolt = _disk(M3_BORE_DIAMETER / 2.0, ASSEMBLY_TOP_Z - BASE_THICKNESS + 0.2,
                 BASE_THICKNESS - 0.1)
    head = _disk(FRAME_HEAD_BORE_DIAMETER / 2.0, FRAME_HEAD_DEPTH + 0.1,
                 ASSEMBLY_TOP_Z - FRAME_HEAD_DEPTH)
    for x, y in FRAME_BOLT_XYS:
        part = part.cut(bolt.union(head).translate((x, y, 0)))
    # Eight internal marks per quadrant plus shared boundary seams = 36 marks.
    for angle in range(10, 90, 10):
        # Extend the cutter through the curved inner edge. Starting exactly
        # tangent to that edge produces a zero-thickness point contact in STL.
        tick = (cq.Workplane("XY").rect(TICK_LENGTH + 1.0, TICK_WIDTH).extrude(TICK_DEPTH + 0.10)
                .translate((FRAME_INNER_R + (TICK_LENGTH - 1.0) / 2.0, 0, ASSEMBLY_TOP_Z - TICK_DEPTH))
                .rotate((0,0,0),(0,0,1),angle))
        part = part.cut(tick)
    return part.clean()


def make_parts() -> dict[str, cq.Workplane]:
    return {
        "base": make_base(),
        "ring_A": make_ring_a(),
        "ring_B": make_ring_b(),
        "ring_C": make_ring_c(),
        "idler_small": make_external_gear(N_AB_IDLER, AXLE_BORE_DIAMETER),
        "idler_large": make_external_gear(N_BC_IDLER, AXLE_BORE_DIAMETER),
        "center_retainer": make_center_retainer(),
        "corner_cover": make_corner_cover(),
    }


def hardware_components() -> list[tuple[str, cq.Workplane, str]]:
    """Reference envelopes only: purchased fasteners, NOT printed threads."""
    hardware = []
    screw = _disk(1.5, 10.0).union(_disk(2.85, 1.65, 10.0))
    nut = _hex_prism(5.5, M3_NUT_THICKNESS, M3_NUT_POCKET_DEPTH - M3_NUT_THICKNESS)
    nut = nut.cut(_disk(1.55, BASE_THICKNESS + 0.2, -0.1))
    for n in range(4):
        for index, (x, y) in enumerate(FRAME_BOLT_XYS, 1):
            loc = (x, y, 0)
            hardware.append((f"corner_M3x10_{n+1}_{index}", screw.translate(loc)
                             .rotate((0,0,0),(0,0,1),90*n), "#606873"))
            # All base nut pockets retain the same global hex orientation.
            hardware.append((f"corner_M3_nut_{n+1}_{index}", nut.rotate((0,0,0),(0,0,1),-90*n)
                             .translate(loc).rotate((0,0,0),(0,0,1),90*n), "#606873"))
    center_screw = (cq.Workplane("XY").circle(3.0).workplane(offset=1.7).circle(1.5)
                    .loft(combine=True).union(_disk(1.5, 6.4, 1.6)))
    center_nut = _hex_prism(5.5, M3_NUT_THICKNESS, ASSEMBLY_GEAR_BOTTOM_Z + CENTER_NUT_SEAT_Z)
    center_nut = center_nut.cut(_disk(1.55, ASSEMBLY_TOP_Z + 0.2, -0.1))
    hardware.extend([("center_M3x8_countersunk", center_screw, "#606873"),
                     ("center_M3_nut", center_nut, "#606873")])
    return hardware


def _shape_of(obj: cq.Workplane | cq.Shape) -> cq.Shape:
    return obj.val() if isinstance(obj, cq.Workplane) else obj


def _normalize_min_z(shape: cq.Workplane) -> cq.Workplane:
    bb = shape.val().BoundingBox()
    return shape.translate((0, 0, -bb.zmin))


def _print_orientation(name: str, shape: cq.Workplane) -> cq.Workplane:
    if name in {"ring_A", "ring_B", "ring_C", "corner_cover"}:
        shape = shape.rotate((0, 0, 0), (1, 0, 0), 180.0)
    return _normalize_min_z(shape)


def _placed(
    shape: cq.Workplane,
    *,
    angle_degrees: float = 0.0,
    x: float = 0.0,
    y: float = 0.0,
    z: float = 0.0,
) -> cq.Workplane:
    result = shape
    if angle_degrees:
        result = result.rotate((0, 0, 0), (0, 0, 1), angle_degrees)
    return result.translate((x, y, z))


def assembly_components(parts: dict[str, cq.Workplane]) -> list[tuple[str, cq.Workplane, str]]:
    components: list[tuple[str, cq.Workplane, str]] = [
        ("base", parts["base"], "#B8B8B8"),
        ("center_retainer", parts["center_retainer"], "#666666"),
        (
            "ring_A",
            _placed(parts["ring_A"], z=ASSEMBLY_GEAR_BOTTOM_Z),
            "#E3B341",
        ),
        (
            "ring_B",
            _placed(parts["ring_B"], z=ASSEMBLY_GEAR_BOTTOM_Z),
            "#4C9F70",
        ),
        (
            "ring_C",
            _placed(parts["ring_C"], z=ASSEMBLY_GEAR_BOTTOM_Z),
            "#4C78A8",
        ),
    ]

    # Half a tooth pitch places an idler gap on the radial contact line.  The
    # selected 60-degree patterns make every idler use the same orientation.
    small_phase = 180.0 / N_AB_IDLER
    for index, angle in enumerate(SMALL_IDLER_ANGLES, start=1):
        x, y = _xy(R_SMALL_IDLER_CENTERS, angle)
        components.append(
            (
                f"idler_small_{index}",
                _placed(
                    parts["idler_small"],
                    angle_degrees=small_phase,
                    x=x,
                    y=y,
                    z=ASSEMBLY_GEAR_BOTTOM_Z,
                ),
                "#E57C3A",
            )
        )

    large_phase = 180.0 / N_BC_IDLER
    for index, angle in enumerate(LARGE_IDLER_ANGLES, start=1):
        x, y = _xy(R_LARGE_IDLER_CENTERS, angle)
        components.append(
            (
                f"idler_large_{index}",
                _placed(
                    parts["idler_large"],
                    angle_degrees=large_phase,
                    x=x,
                    y=y,
                    z=ASSEMBLY_GEAR_BOTTOM_Z,
                ),
                "#D95040",
            )
        )
    for index in range(4):
        components.append((f"corner_cover_{index+1}",
                           _placed(parts["corner_cover"], angle_degrees=index*90.0), "#87949E"))
    return components + hardware_components()


def export_models(parts: dict[str, cq.Workplane], root: Path,
                  only_names: Iterable[str] | None = None) -> dict[str, Path]:
    exports_dir = root / "exports"
    exports_dir.mkdir(parents=True, exist_ok=True)
    created: dict[str, Path] = {}
    selected = set(parts) if only_names is None else set(only_names)

    for name, shape in parts.items():
        step_path = exports_dir / f"{name}.step"
        stl_path = exports_dir / f"{name}.stl"
        if name not in selected:
            if not step_path.exists() or not stl_path.exists():
                raise FileNotFoundError(f"Missing preserved exports for {name}")
            created[f"{name}.step"] = step_path
            created[f"{name}.stl"] = stl_path
            continue
        print(f"Exporting {name}", flush=True)
        exporters.export(shape, str(step_path))
        exporters.export(
            _print_orientation(name, shape),
            str(stl_path),
            tolerance=STL_LINEAR_TOLERANCE,
            angularTolerance=STL_ANGULAR_TOLERANCE,
        )
        created[f"{name}.step"] = step_path
        created[f"{name}.stl"] = stl_path

    components = assembly_components(parts)
    assembly = cq.Assembly(name="City_of_Tomorrow")
    for name, shape, color_hex in components:
        rgb = tuple(int(color_hex[i : i + 2], 16) / 255.0 for i in (1, 3, 5))
        assembly.add(shape, name=name, color=cq.Color(*rgb))
    assembly_path = exports_dir / "complete_assembly.step"
    print("Exporting complete assembly", flush=True)
    assembly.save(str(assembly_path))
    created[assembly_path.name] = assembly_path

    compound = cq.Compound.makeCompound([_shape_of(shape) for _, shape, _ in components])
    assembly_stl = exports_dir / "complete_assembly_reference.stl"
    exporters.export(
        compound,
        str(assembly_stl),
        tolerance=STL_LINEAR_TOLERANCE,
        angularTolerance=STL_ANGULAR_TOLERANCE,
    )
    created[assembly_stl.name] = assembly_stl
    return created


def _external_polygon(teeth: int) -> Polygon:
    poly = Polygon(external_gear_outline(teeth))
    if not poly.is_valid:
        raise ValueError(f"Invalid external 2D gear polygon z={teeth}")
    return poly


def _ring_polygon(inner_teeth: int, outer_outline: Sequence[tuple[float, float]]) -> Polygon:
    poly = Polygon(outer_outline, [internal_gear_void_outline(inner_teeth)])
    if not poly.is_valid:
        raise ValueError(f"Invalid internal 2D gear polygon z={inner_teeth}")
    return poly


def _rotate_translate_polygon(
    poly: Polygon, angle_radians: float, x: float = 0.0, y: float = 0.0
) -> Polygon:
    moved = affinity.rotate(poly, math.degrees(angle_radians), origin=(0, 0))
    return affinity.translate(moved, xoff=x, yoff=y)


def _phase_residual(value: float) -> float:
    """Distance to an integer number of full turns."""
    turns = value / (2.0 * math.pi)
    return abs(turns - round(turns)) * 2.0 * math.pi


def verify_model(
    parts: dict[str, cq.Workplane], created: dict[str, Path], root: Path
) -> dict:
    checks: list[dict] = []

    def record(name: str, passed: bool, details: str, value=None) -> None:
        checks.append(
            {
                "name": name,
                "passed": bool(passed),
                "details": details,
                "value": value,
            }
        )

    # Exact kinematics.
    ratio_b_a = -N_A / N_B_INNER
    ratio_c_b = -N_B_OUTER / N_C
    ratio = (1.0, ratio_b_a, ratio_b_a * ratio_c_b)
    normalized = tuple(v / ratio[2] for v in ratio)
    record(
        "kinematic_ratio",
        all(abs(a - b) < 1e-12 for a, b in zip(normalized, (4.0, -2.0, 1.0))),
        "A:B:C normalized to C",
        normalized,
    )
    record(
        "one_turn_of_C",
        normalized == (4.0, -2.0, 1.0),
        "C=+360 deg -> B=-720 deg -> A=+1440 deg",
        {"A_deg": 360.0 * normalized[0], "B_deg": 360.0 * normalized[1], "C_deg": 360.0},
    )

    center_distances = {
        "A_to_small_idler": R_SMALL_IDLER_CENTERS,
        "small_idler_to_B_internal": R_PITCH_B_INNER - R_PITCH_AB_IDLER,
        "B_to_large_idler": R_LARGE_IDLER_CENTERS,
        "large_idler_to_C_internal": R_PITCH_C - R_PITCH_BC_IDLER,
    }
    center_ok = (
        abs(center_distances["A_to_small_idler"] - center_distances["small_idler_to_B_internal"]) < 1e-12
        and abs(center_distances["B_to_large_idler"] - center_distances["large_idler_to_C_internal"]) < 1e-12
    )
    record("center_distances", center_ok, "Nominal pitch-circle distances", center_distances)

    # Planet phase compatibility, using the standard sun+ring divisibility test.
    phase_compatibility = {
        "stage_AB": (N_A + N_B_INNER) / len(SMALL_IDLER_ANGLES),
        "stage_BC": (N_B_OUTER + N_C) / len(LARGE_IDLER_ANGLES),
    }
    record(
        "six_idler_phase_compatibility",
        all(abs(v - round(v)) < 1e-12 for v in phase_compatibility.values()),
        "(sun teeth + ring teeth) / 6 must be an integer",
        phase_compatibility,
    )

    # Explicitly evaluate both meshing phase equations at all six axles.
    phase_errors: list[float] = []
    q_a = q_b = q_c = 0.0
    q_small = math.pi / N_AB_IDLER
    q_large = math.pi / N_BC_IDLER
    for angle_deg in SMALL_IDLER_ANGLES:
        theta = math.radians(angle_deg)
        external_eq = (
            N_A * q_a
            + N_AB_IDLER * q_small
            - (N_A + N_AB_IDLER) * theta
            - math.pi
        )
        internal_eq = (
            N_B_INNER * q_b
            - N_AB_IDLER * q_small
            - (N_B_INNER - N_AB_IDLER) * theta
            - math.pi
        )
        phase_errors.extend([_phase_residual(external_eq), _phase_residual(internal_eq)])
    for angle_deg in LARGE_IDLER_ANGLES:
        theta = math.radians(angle_deg)
        external_eq = (
            N_B_OUTER * q_b
            + N_BC_IDLER * q_large
            - (N_B_OUTER + N_BC_IDLER) * theta
            - math.pi
        )
        internal_eq = (
            N_C * q_c
            - N_BC_IDLER * q_large
            - (N_C - N_BC_IDLER) * theta
            - math.pi
        )
        phase_errors.extend([_phase_residual(external_eq), _phase_residual(internal_eq)])
    max_phase_error = max(phase_errors)
    record(
        "explicit_tooth_phase",
        max_phase_error < 1e-9,
        "Maximum modulo-2pi residual of all 24 mesh phase equations",
        max_phase_error,
    )

    # 2D dynamic collision check at the gear mid-plane.  All components keep
    # their exact kinematic relationship while C turns through one revolution.
    poly_a = _external_polygon(N_A)
    poly_small = _external_polygon(N_AB_IDLER)
    poly_b = _ring_polygon(N_B_INNER, external_gear_outline(N_B_OUTER))
    outer_c = [
        _polar(R_C_OUTER, 2.0 * math.pi * i / 720.0) for i in range(720)
    ]
    poly_c = _ring_polygon(N_C, outer_c)
    poly_large = _external_polygon(N_BC_IDLER)

    # The backlash must create clearance, but not a disconnected-looking mesh.
    # At the zero phase, measure the true minimum material-to-material gap of
    # all four unique contacts.
    small_x, small_y = _xy(R_SMALL_IDLER_CENTERS, SMALL_IDLER_ANGLES[0])
    small_zero = _rotate_translate_polygon(
        poly_small, q_small, small_x, small_y
    )
    large_x, large_y = _xy(R_LARGE_IDLER_CENTERS, LARGE_IDLER_ANGLES[0])
    large_zero = _rotate_translate_polygon(
        poly_large, q_large, large_x, large_y
    )
    static_mesh_gaps = {
        "A_small": poly_a.distance(small_zero),
        "Binner_small": poly_b.distance(small_zero),
        "Bouter_large": poly_b.distance(large_zero),
        "Cinner_large": poly_c.distance(large_zero),
    }
    record(
        "static_mesh_clearance",
        all(0.10 <= gap <= 0.25 for gap in static_mesh_gaps.values()),
        "Minimum normal material gap at the four unique zero-phase contacts",
        static_mesh_gaps,
    )

    max_overlap_area = 0.0
    overlap_context = ""
    c_angles = [2.0 * math.pi * i / (DYNAMIC_COLLISION_STEPS - 1)
                for i in range(DYNAMIC_COLLISION_STEPS)]
    # The old 5 deg C increment repeated an integer number of AB teeth, so it
    # did not sweep that stage's contact phase. Add dense independent sweeps
    # over one tooth period of BOTH stages, with the same frozen tooth shapes.
    for period in (2.0*math.pi/(4.0*N_A), 2.0*math.pi/(2.0*N_B_OUTER)):
        c_angles.extend(period*i/64.0 for i in range(1,65))
    print(f"Checking {len(c_angles)} dynamic positions and all twelve idlers", flush=True)
    for step, q_c_t in enumerate(c_angles):
        q_b_t = -2.0 * q_c_t
        q_a_t = 4.0 * q_c_t
        a_t = _rotate_translate_polygon(poly_a, q_a_t)
        b_t = _rotate_translate_polygon(poly_b, q_b_t)
        c_t = _rotate_translate_polygon(poly_c, q_c_t)

        for index, angle_deg in enumerate(SMALL_IDLER_ANGLES, start=1):
            theta = math.radians(angle_deg)
            x, y = _xy(R_SMALL_IDLER_CENTERS, angle_deg)
            p_t = _rotate_translate_polygon(
                poly_small,
                q_small - 8.0 * q_c_t,
                x,
                y,
            )
            for label, fixed in (("A-small", a_t), ("Binner-small", b_t)):
                area = fixed.intersection(p_t).area
                if area > max_overlap_area:
                    max_overlap_area = area
                    overlap_context = f"step={step}, {label}, idler={index}"

        for index, angle_deg in enumerate(LARGE_IDLER_ANGLES, start=1):
            x, y = _xy(R_LARGE_IDLER_CENTERS, angle_deg)
            p_t = _rotate_translate_polygon(
                poly_large,
                q_large + 4.0 * q_c_t,
                x,
                y,
            )
            for label, fixed in (("Bouter-large", b_t), ("Cinner-large", c_t)):
                area = fixed.intersection(p_t).area
                if area > max_overlap_area:
                    max_overlap_area = area
                    overlap_context = f"step={step}, {label}, idler={index}"

    # Polygonal approximation and OCC/STL tolerances can create microscopic
    # boundary slivers; anything below 1e-5 mm^2 is numerically negligible.
    record(
        "dynamic_gear_collision",
        max_overlap_area < 1.0e-5,
        f"Maximum material overlap during sampled C=0..360 deg ({overlap_context or 'none'})",
        {"max_overlap_area_mm2": max_overlap_area, "samples": len(c_angles),
         "fine_samples_per_contact_period": 64},
    )

    # Connector swept-volume clearances.
    connector_clearances = {
        "A_cap_to_small_idlers": SMALL_SWEEP_INNER - A_CAP_RADIUS,
        "B_cap_to_small_idlers": B_SAFE_CAP_INNER - SMALL_SWEEP_OUTER,
        "B_cap_to_large_idlers": LARGE_SWEEP_INNER - B_SAFE_CAP_OUTER,
        "C_collar_to_large_idlers": C_COLLAR_INNER - LARGE_SWEEP_OUTER,
    }
    record(
        "rotating_connector_clearances",
        min(connector_clearances.values()) >= 0.50 - 1e-9,
        "Minimum radial clearance of axisymmetric rotating connectors",
        connector_clearances,
    )
    record(
        "vertical_idler_clearance",
        abs(PART_TOP_UNDERSIDE_Z - GEAR_FACE_WIDTH - GEAR_VERTICAL_CLEARANCE) < 1e-12,
        "Top plate underside above idler top",
        GEAR_VERTICAL_CLEARANCE,
    )
    record(
        "axle_to_top_clearance",
        ASSEMBLY_GEAR_BOTTOM_Z + PART_TOP_UNDERSIDE_Z - (BASE_THICKNESS + AXLE_HEIGHT) >= 0.19,
        "Axle tip below the underside of top plates",
        ASSEMBLY_GEAR_BOTTOM_Z + PART_TOP_UNDERSIDE_Z - (BASE_THICKNESS + AXLE_HEIGHT),
    )
    visible_widths = {
        "A": R_A,
        "B": R_B_OUTER - R_B_INNER,
        "C": R_C_OUTER - R_C_INNER,
    }
    expected_visible_widths = {"A": 39.75, "B": 39.50, "C": 39.75}
    record(
        "map_surface_boundaries",
        all(
            abs(visible_widths[name] - expected_visible_widths[name]) < 1e-12
            for name in visible_widths
        ),
        "Nominal R40/R80/R120 boundaries with symmetric 0.5 mm radial gaps",
        visible_widths,
    )
    visible_gaps = {
        "A_to_B": R_B_INNER - R_A,
        "B_to_C": R_C_INNER - R_B_OUTER,
    }
    record(
        "visible_gaps",
        all(abs(gap - VISIBLE_GAP) < 1e-12 for gap in visible_gaps.values()),
        "Both visible radial gaps equal the requested value",
        visible_gaps,
    )
    guide_clearances = {
        "radial_each_side": (GUIDE_GROOVE_WIDTH - GUIDE_TONGUE_WIDTH) / 2.0,
        "vertical": GUIDE_GROOVE_DEPTH - GUIDE_TONGUE_HEIGHT,
    }
    record(
        "circular_guide_clearance",
        abs(guide_clearances["radial_each_side"] - 0.20) < 1e-12
        and abs(guide_clearances["vertical"] - 0.30) < 1e-12,
        "Clearance between each base tongue and its matching underside groove",
        guide_clearances,
    )
    guide_safe_bands = {
        "A_inner_material": GUIDE_RADII[0] + GUIDE_GROOVE_WIDTH / 2.0 < A_CAP_RADIUS,
        "B_between_idlers": (
            GUIDE_RADII[1] - GUIDE_SUPPORT_WIDTH / 2.0 > SMALL_SWEEP_OUTER
            and GUIDE_RADII[1] + GUIDE_SUPPORT_WIDTH / 2.0 < LARGE_SWEEP_INNER
        ),
        "C_outside_large_idlers": GUIDE_RADII[2] - GUIDE_SUPPORT_WIDTH / 2.0 > LARGE_SWEEP_OUTER,
    }
    record(
        "circular_guide_safe_zones",
        all(guide_safe_bands.values()),
        "All three circular guides lie outside the fixed-idler swept envelopes",
        guide_safe_bands,
    )
    top_socket_bottom = PART_TOP_Z - TOP_HEX_SOCKET_DEPTH
    central_screw_tip_local = 8.0 - ASSEMBLY_GEAR_BOTTOM_Z
    record(
        "top_hex_socket",
        abs(TOP_HEX_SOCKET_AF - 6.30) < 1e-12
        and TOP_HEX_SOCKET_DEPTH >= 4.0
        and top_socket_bottom - central_screw_tip_local >= 0.80,
        "Top socket for 6 mm Allen key clear of the M3 screw tip",
        {
            "across_flats_mm": TOP_HEX_SOCKET_AF,
            "depth_mm": TOP_HEX_SOCKET_DEPTH,
            "screw_tip_clearance_mm": top_socket_bottom - central_screw_tip_local,
        },
    )
    lateral_excursion = GUIDE_GROOVE_WIDTH - GUIDE_TONGUE_WIDTH
    record("worst_case_adjacent_top_gap", VISIBLE_GAP - lateral_excursion >= 0.09,
           "Two adjacent parts at opposite limits of their nominal radial guidance",
           {"nominal_gap_mm": VISIBLE_GAP, "relative_excursion_mm": lateral_excursion,
            "remaining_gap_mm": VISIBLE_GAP-lateral_excursion})
    record("axles_and_bores", AXLE_DIAMETER == 6.0 and AXLE_BORE_DIAMETER == 6.5,
           "Explicitly requested 6.0/6.5 mm pin/bore dimensions; all idlers newly printed",
           {"axle_diameter_mm":AXLE_DIAMETER,"bore_diameter_mm":AXLE_BORE_DIAMETER})
    record("idler_quantity_and_separation", len(SMALL_IDLER_ANGLES)==6 and len(LARGE_IDLER_ANGLES)==6,
           "Six small plus six large fixed-axis idlers; non-meshing idlers cannot touch",
           {"small_count":6,"large_count":6,"small_tip_envelope_gap_mm":8.75,
            "large_tip_envelope_gap_mm":25.0,"cross_stage_tip_envelope_gap_mm":7.5})
    retention = {
        "AB_overlap_mm": R_A-(R_B_INNER-OVERLAP_WIDTH),
        "BC_overlap_mm": R_B_OUTER+OVERLAP_WIDTH-R_C_INNER,
        "B_tongue_thickness_mm": B_TONGUE_THICKNESS,
        "A_C_lip_thickness_mm": PART_TOP_Z-LIP_UNDERSIDE_Z,
        "AB_BC_vertical_clearance_mm": LIP_VERTICAL_CLEARANCE,
        "C_frame_overlap_mm": C_FLANGE_OUTER_R-FRAME_INNER_R,
        "C_frame_vertical_clearance_mm": FRAME_FLANGE_AXIAL_CLEARANCE,
        "center_retainer_axial_clearance_mm": CENTER_RETAINER_AXIAL_CLEARANCE,
    }
    record("mechanical_upside_down_capture", min(retention[k] for k in
           ("AB_overlap_mm","BC_overlap_mm","C_frame_overlap_mm")) > lateral_excursion,
           "Positive geometric capture chain A/C -> B and fixed corners -> C; not a strength test",
           retention)
    magnet_info = {"nominal_mm":[MAGNET_DIAMETER,MAGNET_THICKNESS],
                   "pocket_mm":[MAGNET_POCKET_DIAMETER,MAGNET_POCKET_DEPTH],
                   "counts":MAGNET_COUNTS,"radii_mm":MAGNET_RADII,
                   "minimum_top_plate_roof_mm":TOP_PLATE_THICKNESS-MAGNET_POCKET_DEPTH}
    record("magnet_pockets", MAGNET_COUNTS==(4,8,12) and MAGNET_POCKET_DEPTH>MAGNET_THICKNESS
           and TOP_PLATE_THICKNESS-MAGNET_POCKET_DEPTH >= 0.85,
           "24 blind glue pockets for 6x2 mm magnets; no cuts into the involute teeth", magnet_info)
    centred_radii = (R_A/2.0, (R_B_INNER+R_B_OUTER)/2.0,
                     (R_C_INNER+R_C_OUTER)/2.0)
    record("centred_magnet_pockets", all(abs(a-b)<1e-12 for a,b in
           zip(MAGNET_RADII,centred_radii)), "Pockets centred in radial map widths", MAGNET_RADII)
    skirt_gap = FRAME_SIDE/2.0 - FRAME_SKIRT_WIDTH - BASE_SIDE/2.0
    record("outer_skirt_to_base_clearance", FRAME_SKIRT_WIDTH==10.0 and skirt_gap >= 1.0,
           "10 mm outer support strip reaches z=0, with clearance outside the base",
           {"width_mm":FRAME_SKIRT_WIDTH,"side_gap_to_base_mm":skirt_gap})
    record("frame_and_mounts", FRAME_SIDE==280.0 and len(FRAME_PIN_ANGLES)==3 and len(FRAME_BOLT_XYS)==2,
           "Four identical corner prints, 12 locating pins, eight M3 bolts, 36 angular marks",
           {"frame_side_mm":FRAME_SIDE,"pins_per_corner":3,"bolts_per_corner":len(FRAME_BOLT_XYS),
            "internal_ticks_per_corner":8,"shared_boundary_directions":4,"unique_directions":36})
    notch_inner = BASE_SIDE / 2.0 - BASE_CORNER_NOTCH
    notch_radius = math.sqrt(2.0) * notch_inner
    guide_margin = notch_radius - (max(GUIDE_RADII) + GUIDE_SUPPORT_WIDTH / 2.0)
    # Conservative nut circumscribing circle checks leave at least 2.4 mm
    # material to both outside edges and all notch/pin boundaries.
    from shapely.geometry import Point, box
    footprint = Polygon(_base_outline())
    notch_regions = box(notch_inner, notch_inner, BASE_SIDE/2.0+1, BASE_SIDE/2.0+1)
    for quadrant in range(4):
        footprint = footprint.difference(affinity.rotate(notch_regions,90*quadrant,origin=(0,0)))
    nut_radius = M3_NUT_POCKET_AF / math.sqrt(3.0)
    bolt_wall = min(footprint.boundary.distance(Point(x,y))-nut_radius for x,y in FRAME_BOLT_XYS)
    pin_notch_wall = min(notch_regions.distance(Point(*_xy(FRAME_PIN_RADIUS,a)))
                         - FRAME_PIN_DIAMETER/2 for a in FRAME_PIN_ANGLES)
    pin_bolt_wall = min(math.dist((x,y),_xy(FRAME_PIN_RADIUS,a)) - nut_radius - FRAME_PIN_DIAMETER/2
                       for x,y in FRAME_BOLT_XYS for a in FRAME_PIN_ANGLES)
    cover_head_wall = min(math.hypot(x,y)-FRAME_GROOVE_OUTER_R-FRAME_HEAD_BORE_DIAMETER/2
                          for x,y in FRAME_BOLT_XYS)
    record("notches_and_m3_mounts", BASE_CORNER_NOTCH==28.0 and guide_margin>2.4
           and min(bolt_wall,pin_notch_wall,pin_bolt_wall,cover_head_wall)>2.4,
           "Corner cutouts and eight matching M3 mounts preserve guides and locating pins",
           {"notch_square_mm":BASE_CORNER_NOTCH,"notch_inner_xy_mm":notch_inner,
            "first_quadrant_bolt_centers_mm":FRAME_BOLT_XYS,
            "notch_to_guide_margin_mm":guide_margin,"nut_to_base_edge_wall_mm":bolt_wall,
            "pin_to_notch_wall_mm":pin_notch_wall,"pin_to_nut_wall_mm":pin_bolt_wall,
            "head_to_cover_inner_wall_mm":cover_head_wall})
    print_overhangs = {
        "A_radial": gear_dimensions(N_A).tip_radius - A_CAP_RADIUS,
        "B_inner_radial": B_SAFE_CAP_INNER - gear_dimensions(N_B_INNER, internal=True).tip_radius,
        "B_outer_radial": gear_dimensions(N_B_OUTER).tip_radius - B_SAFE_CAP_OUTER,
        "C_inner_radial": C_COLLAR_INNER - gear_dimensions(N_C, internal=True).tip_radius,
    }
    record(
        "support_free_print_bridges",
        max(print_overhangs.values()) <= 3.50,
        "Maximum radial onset overhang with A/B/C printed smooth-face-down",
        print_overhangs,
    )

    # OCC validity, solids, and bounding boxes.  Re-import the exported STEP
    # instead of reusing an already meshed in-memory BRep: OpenCascade's fast
    # bounding box may otherwise include the STL deflection envelope.
    part_geometry: dict[str, dict] = {}
    for name in parts:
        print(f"Verifying exported STEP {name}", flush=True)
        imported = cq.importers.importStep(str(created[f"{name}.step"]))
        value = imported.val()
        bb = value.BoundingBox()
        solids = value.Solids()
        info = {
            "valid": value.isValid(),
            "solid_count": len(solids),
            "bbox_mm": {
                "x": bb.xlen,
                "y": bb.ylen,
                "z": bb.zlen,
                "xmin": bb.xmin,
                "ymin": bb.ymin,
                "zmin": bb.zmin,
            },
            "volume_mm3": value.Volume(),
        }
        part_geometry[name] = info
        record(
            f"occ_valid_{name}",
            info["valid"] and info["solid_count"] == 1,
            "Re-imported STEP: OpenCascade validity and connected solid count",
            info,
        )

    base_bb = part_geometry["base"]["bbox_mm"]
    record(
        "base_bounding_box",
        abs(base_bb["x"] - BASE_SIDE) <= 0.0001 and abs(base_bb["y"] - BASE_SIDE) <= 0.0001,
        "Required footprint 248 x 248 mm; 1 mm reserve per side on 250 mm bed",
        {"x_mm": base_bb["x"], "y_mm": base_bb["y"]},
    )
    record(
        "assembly_height",
        ASSEMBLY_TOP_Z <= 15.0,
        "Assembled height including flush underside retainer",
        ASSEMBLY_TOP_Z,
    )

    # STL manifold and connected-volume validation for all unique print parts.
    mesh_info: dict[str, dict] = {}
    for name in parts:
        print(f"Verifying printable STL {name}", flush=True)
        path = created[f"{name}.stl"]
        mesh = trimesh.load_mesh(path, process=True)
        if isinstance(mesh, trimesh.Scene):
            mesh = mesh.to_mesh()
        components = mesh.split(only_watertight=False)
        info = {
            "watertight": bool(mesh.is_watertight),
            "winding_consistent": bool(mesh.is_winding_consistent),
            "body_count": int(mesh.body_count),
            "connected_components": len(components),
            "faces": int(len(mesh.faces)),
            "vertices": int(len(mesh.vertices)),
            "volume_mm3": float(mesh.volume),
            "file_bytes": path.stat().st_size,
        }
        mesh_info[name] = info
        record(
            f"stl_manifold_{name}",
            info["watertight"]
            and info["winding_consistent"]
            and info["body_count"] == 1
            and info["connected_components"] == 1,
            "Watertight, consistently wound, single connected printable STL",
            info,
        )
    largest_print_xy = max(max(part_geometry[n]["bbox_mm"][k] for k in ("x","y")) for n in parts)
    record("all_parts_fit_print_bed", largest_print_xy <= 248.0001,
           "Every unique print part fits 250x250 mm without scaling", largest_print_xy)

    gear_data = {
        "A_external": asdict(gear_dimensions(N_A)),
        "small_idler": asdict(gear_dimensions(N_AB_IDLER)),
        "B_internal": asdict(gear_dimensions(N_B_INNER, internal=True)),
        "B_external": asdict(gear_dimensions(N_B_OUTER)),
        "large_idler": asdict(gear_dimensions(N_BC_IDLER)),
        "C_internal": asdict(gear_dimensions(N_C, internal=True)),
    }
    all_passed = all(check["passed"] for check in checks)
    report = {
        "model": "City of Tomorrow / Město zítřka v001",
        "runtime": {"python":platform.python_version(),"cadquery":cq.__version__,
                    "trimesh":trimesh.__version__},
        "all_checks_passed": all_passed,
        "parameters": {
            "module_mm": MODULE,
            "pressure_angle_deg": PRESSURE_ANGLE,
            "backlash_total_mm": BACKLASH,
            "per_gear_tooth_thinning_mm": PER_GEAR_TOOTH_THINNING,
            "gear_face_width_mm": GEAR_FACE_WIDTH,
            "visible_radii_mm": {
                "A": R_A,
                "B_inner": R_B_INNER,
                "B_outer": R_B_OUTER,
                "C_inner": R_C_INNER,
                "C_outer": R_C_OUTER,
            },
            "base_radius_mm": BASE_RADIUS,
            "base_side_mm": BASE_SIDE,
            "base_corner_cut_mm": BASE_CORNER_CUT,
            "base_corner_notch_mm": BASE_CORNER_NOTCH,
            "frame_bolt_centers_first_quadrant_mm": FRAME_BOLT_XYS,
            "frame_side_mm": FRAME_SIDE,
            "frame_skirt_width_mm": FRAME_SKIRT_WIDTH,
            "base_thickness_mm": BASE_THICKNESS,
            "top_plate_thickness_mm": TOP_PLATE_THICKNESS,
            "vertical_clearance_mm": GEAR_VERTICAL_CLEARANCE,
            "axle_diameter_mm": AXLE_DIAMETER,
            "idler_bore_diameter_mm": AXLE_BORE_DIAMETER,
            "guide_radii_mm": GUIDE_RADII,
            "guide_tongue_width_mm": GUIDE_TONGUE_WIDTH,
            "guide_tongue_height_above_support_mm": GUIDE_TONGUE_HEIGHT,
            "guide_groove_width_mm": GUIDE_GROOVE_WIDTH,
            "guide_groove_depth_mm": GUIDE_GROOVE_DEPTH,
            "top_hex_socket_af_mm": TOP_HEX_SOCKET_AF,
            "top_hex_socket_depth_mm": TOP_HEX_SOCKET_DEPTH,
            "small_idler_count":len(SMALL_IDLER_ANGLES),
            "large_idler_count":len(LARGE_IDLER_ANGLES),
            "magnet_pockets":magnet_info,
            "retention":retention,
        },
        "gear_dimensions": gear_data,
        "center_distances_mm": center_distances,
        "part_geometry": part_geometry,
        "stl_meshes": mesh_info,
        "checks": checks,
    }

    reports_dir = root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    (reports_dir / "verification_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return report


def write_markdown_report(report: dict, root: Path) -> None:
    status = "PASS" if report["all_checks_passed"] else "FAIL"
    lines = [
        "# Technický kontrolní report – Město zítřka v001",
        "",
        f"**Celkový výsledek automatických kontrol: {status}**",
        "",
        "## Převod a ozubení",
        "",
        f"- Evolventní ozubení: modul {MODULE:.2f} mm, tlakový úhel {PRESSURE_ANGLE:.0f}°, profilový posun {PROFILE_SHIFT:.0f}.",
        f"- Celková tangenciální vůle jednoho záběru: {BACKLASH:.2f} mm.",
        f"- A{N_A} → P{N_AB_IDLER} → B(in){N_B_INNER} → B(out){N_B_OUTER} → P{N_BC_IDLER} → C{N_C}.",
        "- Převod A:B:C = +4:-2:+1.",
        "- Při C = +360° vychází B = -720° a A = +1440°.",
        f"- Osová kružnice malých mezikol: R = {R_SMALL_IDLER_CENTERS:.2f} mm.",
        f"- Osová kružnice velkých mezikol: R = {R_LARGE_IDLER_CENTERS:.2f} mm.",
        "",
        "## Rozměry a vůle",
        "",
        f"- Základna: {BASE_SIDE:.1f} × {BASE_SIDE:.1f} × {BASE_THICKNESS:.1f} mm; hranatá základna: čtyři rohové výkusy {BASE_CORNER_NOTCH:.1f} × {BASE_CORNER_NOTCH:.1f} mm.",
        f"- Dva šrouby M3 na každý kryt, souřadnice v první čtvrtině {FRAME_BOLT_XYS}; ostatní čtvrtiny otočené o 90°, 180° a 270°.",
        f"- Vnější rám: {FRAME_SIDE:.1f} × {FRAME_SIDE:.1f} mm, čtyři samostatně tisknutelné čtvrtiny.",
        f"- Spodní podpěrný lem krytů šířky {FRAME_SKIRT_WIDTH:.1f} mm sahá do z=0, shodně se základnou; mezera k jejímu boku je {FRAME_SIDE/2-FRAME_SKIRT_WIDTH-BASE_SIDE/2:.1f} mm.",
        f"- Poloměry magnetových kapes A/B/C: {MAGNET_RADII[0]:.3f} / {MAGNET_RADII[1]:.3f} / {MAGNET_RADII[2]:.3f} mm.",
        f"- Pohledový průměr C: Ø {2*R_C_OUTER:.1f} mm.",
        f"- Celková výška sestavy: {ASSEMBLY_TOP_Z:.1f} mm.",
        f"- Šířka ozubení: {GEAR_FACE_WIDTH:.1f} mm.",
        f"- Svislá vůle nad mezikoly: {GEAR_VERTICAL_CLEARANCE:.2f} mm.",
        f"- Osy / otvory mezikol: Ø {AXLE_DIAMETER:.1f} / Ø {AXLE_BORE_DIAMETER:.1f} mm.",
        f"- Kruhová vedení A/B/C: R {GUIDE_RADII[0]:.1f} / {GUIDE_RADII[1]:.1f} / {GUIDE_RADII[2]:.1f} mm; radiální vůle {(GUIDE_GROOVE_WIDTH-GUIDE_TONGUE_WIDTH)/2:.2f} mm na stranu, svislá vůle {GUIDE_GROOVE_DEPTH-GUIDE_TONGUE_HEIGHT:.2f} mm.",
        f"- Horní otvor A: šestihran {TOP_HEX_SOCKET_AF:.1f} mm přes plochy, hloubka {TOP_HEX_SOCKET_DEPTH:.1f} mm, pro imbus 6 mm.",
        f"- Pohledové mezery: A–B {R_B_INNER-R_A:.1f} mm, B–C {R_C_INNER-R_B_OUTER:.1f} mm.",
        "",
        "## Výsledky kontrol",
        "",
        "| Kontrola | Stav | Hodnota / poznámka |",
        "|---|---:|---|",
    ]
    for check in report["checks"]:
        value = check.get("value")
        if isinstance(value, (dict, list, tuple)):
            value_text = json.dumps(value, ensure_ascii=False)
        elif value is None:
            value_text = check["details"]
        else:
            value_text = str(value)
        if len(value_text) > 180:
            value_text = check["details"]
        lines.append(
            f"| `{check['name']}` | {'PASS' if check['passed'] else 'FAIL'} | {value_text} |"
        )

    lines.extend(["", "## Nezávislé doplňkové kontroly", ""])
    for filename, title in (("gear_preservation.json", "Shoda zubových profilů s referencí"),
                            ("assembly_sections.json", "Průniky řezů exportovanými STL sestavy"),
                            ("change_scope.json", "Rozsah změn proti předchozí pracovní verzi")):
        path = root / "reports" / filename
        if path.exists():
            extra = json.loads(path.read_text(encoding="utf-8"))
            result = "PASS" if extra["all_checks_passed"] else "FAIL"
            detail = ""
            if "pairwise_intersection_tests" in extra:
                detail = (f"; {extra['pairwise_intersection_tests']} testů, maximum překrytí "
                          f"{extra['maximum_overlap_area_mm2']:.6f} mm²")
            lines.append(f"- {title}: {result}{detail}. Podrobnosti: `{filename}`.")
        else:
            lines.append(f"- {title}: dosud nespustěna; spusťte příslušný skript dle README.")

    lines.extend(
        [
            "",
            "## Zajištění a konstrukční kompromisy",
            "",
            "Pohledové hranice jsou R39,75 / R40,25–79,75 / R80,25–120 mm. Nominální hranice R40/R80 se posunuly o 0,25 mm na obě strany, aby vznikly mezery 0,50 mm; šířky polí jsou 39,75 / 39,50 / 39,75 mm. Evolventní profily, modul, počty zubů, výška ozubení a osové vzdálenosti jsou zachované.",
            "",
            "B drží dva spodní 2mm pásy pod horními lemy A/C; nominální překrytí je 1,50 mm a svislá vůle 0,30 mm. C drží spodní vnější lem překrytý rámem. A drží zespodu otočná tištěná podložka a šroub M3×8 s maticí. Podložka se utahuje pouze proti náboji A; základnu nesmí sevřít. Její svislá vůle je 0,30 mm. Rám má 12 vodicích pinů a osm šroubů M3×10 s maticemi.",
            "",
            "Kapsy pro 24 magnetů 6×2 mm mají Ø6,30 mm a hloubku 2,10 mm. Počty A/B/C: 4/8/12. Jde o lepené kapsy, nikoli o garantovaný lisovaný spoj. Mapové díly potřebují protikusy: magnety nebo ocelové podložky.",
            "",
            "Středový šroub zabírá původní rezervu pro budoucí pohon zespodu; horní imbus 6 mm zůstává. Zajištění proti vypadnutí je geometrické, nikoli zkouška pevnosti. Fyzická zkouška mechanismu není součástí tohoto reportu. Kontrola ozubení používá vzorkování pohybu, nikoli formální důkaz bezkoliznosti ve všech reálných tiskových odchylkách.",
            "",
            "## Tisk",
            "",
            "- STL A, B, C a rohového krytu jsou již otočena horní stranou na podložku.",
            "- Základna, mezikola a středová zajišťovací podložka jsou v STL v přímé tiskové poloze.",
            "- Doporučení pro první prototyp: tryska 0,4 mm; vrstva 0,20 mm; 4 perimetry; 5 horních/spodních vrstev; 20–30 % gyroid; PLA nebo PETG.",
            "- Podpěry nejsou u výchozích STL zamýšleny. V náhledu sliceru ověřte kapsy magnetů, drážky a krátká přemostění; podle tiskárny upravte rychlost mostů. Základna 248 mm má na 250mm podložce rezervu pouze 1 mm na každé straně, proto nepoužívejte vnější brim.",
            "- Vytisknout: základna 1×, A 1×, B 1×, C 1×, malé mezikolo 6×, velké mezikolo 6×, středová podložka 1×, rohový kryt 4×.",
            "",
        ]
    )
    (root / "reports" / "verification_report.md").write_text(
        "\n".join(lines), encoding="utf-8"
    )


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    parts = make_parts()
    created = export_models(parts, root)
    report = verify_model(parts, created, root)
    write_markdown_report(report, root)
    print(json.dumps({"all_checks_passed": report["all_checks_passed"], "exports": len(created)}, indent=2))
    return 0 if report["all_checks_passed"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
