#!/usr/bin/env python3
"""v002 "corner crank": hand drive of ring C through a dial in one corner cover.

This module adds to the frozen generator ``city_of_tomorrow.py`` only what the
drive needs.  The frozen module 1.25 gearing (A36/P18/B72, B88/P44/C176) is not
touched: every tooth made here belongs to a separate, new gear train

    dial pinion z=11  ->  idler z=15  ->  external teeth on ring C z=198

with module 1.2 mm.  One turn of the dial turns C by 11/198 = 1/18 of a turn,
which is two game hours (one game hour = 1/36 of a turn of C = one frame mark).

Changed parts:  ring_C               external teeth cut into the outer wall
                corner_cover_crank_v001  one of the four covers, with the cavity
New parts:      crank_chassis, crank_idler
                crank_dial_v001      dial with a socket, turned by the crank_pin
                crank_dial_v002      dial with six ribs, turned by the fingers
                ring_C_test_segment  optional test print of the new teeth
                corner_cover_v002, corner_cover_crank_v002
                                     the covers with a puzzle lock at the seams
Everything else is taken over from v001 as byte-identical files (the plain
cover of v001 under the name corner_cover_v001).  The two dials are
alternatives: one of them is printed, they fit the same place.  So are the two
sets of covers: a frame is made of four covers V001 (butt joints) or of four
covers V002 (puzzle locks), never of both.

Layout.  The dial axle and the idler post stand on one plate, the chassis, so
the distance of the two new gears does not depend on how the parts are put
together.  Ring C keeps its 3 mm top plate above the new teeth, so the teeth
stay invisible from above - and the idler cannot be dropped into them from
above.  The corner is therefore put together like this, with ring C in place:
the chassis with the idler and the dial on it is laid on the base about 3 mm
away from the ring and pushed towards it until the 45 degree frame pin of the
base stops it in its slot; then the crank cover goes on top (its dial pocket
centres the chassis) and is fixed by the two existing M3 screws.

Coordinates follow the frozen generator.  Loose rotating parts (idler, dial,
pin) are modelled around their own axis; the chassis and the cover keep real
assembly coordinates (origin = city centre, Z=0 = table) in the first
quadrant.  The same parts fit any of the four corners.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import cadquery as cq

import city_of_tomorrow as model


# ============================================================================
# DRIVE GEARING (new; separate from the frozen module 1.25 gearing)
# ============================================================================

DRIVE_MODULE = 1.2
DRIVE_N_C = 198  # external teeth on ring C
DRIVE_N_IDLER = 15
DRIVE_N_PINION = 11
DRIVE_RATIO = DRIVE_N_C / DRIVE_N_PINION  # dial turns per one turn of C
DRIVE_SHIFT_C = 0.0
DRIVE_SHIFT_PINION = 0.20
DRIVE_DEDENDUM_FACTOR = model.DEDENDUM_FACTOR
# Same backlash convention as the frozen gearing: every gear is thinned by
# 0.15 mm at the pitch circle, 0.30 mm in total per mesh.
DRIVE_TOOTH_THINNING = model.PER_GEAR_TOOTH_THINNING
DRIVE_INVOLUTE_SAMPLES = 12  # flank samples of the idler and the pinion
DRIVE_C_FLANK_SAMPLES = 4  # the 198 flanks are short and almost straight
DRIVE_ARC_SAMPLES = 3

ALPHA = model.ALPHA


def _inv(angle: float) -> float:
    return math.tan(angle) - angle


def _inv_inverse(value: float) -> float:
    angle = ALPHA
    for _ in range(60):
        angle -= (_inv(angle) - value) / (math.tan(angle) ** 2)
    return angle


def drive_working_angle(z1: int, x1: float, z2: int, x2: float) -> float:
    """Working pressure angle of two external gears meshing without backlash."""
    return _inv_inverse(_inv(ALPHA) + 2.0 * math.tan(ALPHA) * (x1 + x2) / (z1 + z2))


def drive_center_distance(z1: int, x1: float, z2: int, x2: float) -> float:
    reference = DRIVE_MODULE * (z1 + z2) / 2.0
    return reference * math.cos(ALPHA) / math.cos(drive_working_angle(z1, x1, z2, x2))


def _shift_sum_for_center_distance(z1: int, z2: int, distance: float) -> float:
    reference = DRIVE_MODULE * (z1 + z2) / 2.0
    working = math.acos(reference * math.cos(ALPHA) / distance)
    return (_inv(working) - _inv(ALPHA)) * (z1 + z2) / (2.0 * math.tan(ALPHA))


# The idler turns around the existing 45 degree frame pin of the base (R128).
# Its profile shift is chosen so that the mesh with ring C has exactly this
# centre distance; the pinion then follows on the same diagonal.
CRANK_ANGLE = 45.0
IDLER_AXIS_RADIUS = model.FRAME_PIN_RADIUS
DRIVE_SHIFT_IDLER = _shift_sum_for_center_distance(
    DRIVE_N_C, DRIVE_N_IDLER, IDLER_AXIS_RADIUS) - DRIVE_SHIFT_C
DRIVE_PINION_CENTER_DISTANCE = drive_center_distance(
    DRIVE_N_PINION, DRIVE_SHIFT_PINION, DRIVE_N_IDLER, DRIVE_SHIFT_IDLER)
DIAL_AXIS_RADIUS = IDLER_AXIS_RADIUS + DRIVE_PINION_CENTER_DISTANCE
IDLER_XY = model._xy(IDLER_AXIS_RADIUS, CRANK_ANGLE)
DIAL_XY = model._xy(DIAL_AXIS_RADIUS, CRANK_ANGLE)


@dataclass(frozen=True)
class DriveGear:
    teeth: int
    shift: float
    pitch_radius: float
    base_radius: float
    tip_radius: float
    root_radius: float
    tooth_thickness_pitch: float


def drive_gear(teeth: int, shift: float) -> DriveGear:
    rp = DRIVE_MODULE * teeth / 2.0
    return DriveGear(
        teeth=teeth,
        shift=shift,
        pitch_radius=rp,
        base_radius=rp * math.cos(ALPHA),
        tip_radius=rp + DRIVE_MODULE * (1.0 + shift),
        root_radius=rp - DRIVE_MODULE * (DRIVE_DEDENDUM_FACTOR - shift),
        tooth_thickness_pitch=DRIVE_MODULE * (
            math.pi / 2.0 + 2.0 * shift * math.tan(ALPHA)) - DRIVE_TOOTH_THINNING,
    )


GEAR_C = drive_gear(DRIVE_N_C, DRIVE_SHIFT_C)
GEAR_IDLER = drive_gear(DRIVE_N_IDLER, DRIVE_SHIFT_IDLER)
GEAR_PINION = drive_gear(DRIVE_N_PINION, DRIVE_SHIFT_PINION)

# In the reference position of ring C a tooth gap of the new teeth points along
# the 45 degree diagonal.  An idler tooth sits in it; the idler therefore has a
# gap towards the dial and the pinion a tooth towards the idler.
C_TOOTH_PHASE = math.radians(CRANK_ANGLE) + math.pi / DRIVE_N_C
IDLER_ASSEMBLY_ANGLE = CRANK_ANGLE + 180.0
DIAL_ASSEMBLY_ANGLE = CRANK_ANGLE + 180.0


def _half_width(gear: DriveGear, radius: float) -> float:
    """Half angular tooth thickness of an external involute tooth at a radius."""
    half_pitch_thickness = gear.tooth_thickness_pitch / (2.0 * gear.pitch_radius)
    inv_pitch = model._involute_polar_angle(gear.pitch_radius, gear.base_radius)
    return half_pitch_thickness + inv_pitch - model._involute_polar_angle(
        radius, gear.base_radius)


def drive_gear_outline(
    gear: DriveGear, phase: float = 0.0, flank_samples: int = DRIVE_INVOLUTE_SAMPLES
) -> list[tuple[float, float]]:
    """CCW polygon of a true involute external gear of the drive train.

    Same construction as the frozen ``external_gear_outline`` (root land,
    radial run-out below the base circle, involute sampled uniformly in the
    radius, tip land), only with its own module, profile shift and sampling.
    """
    pitch = 2.0 * math.pi / gear.teeth
    flank_start_radius = max(gear.root_radius, gear.base_radius)
    h_start = _half_width(gear, flank_start_radius)
    h_tip = _half_width(gear, gear.tip_radius)
    if h_tip <= 0:
        raise ValueError(f"Drive gear z={gear.teeth}: involute closes before tip")

    radii = [
        flank_start_radius
        + (gear.tip_radius - flank_start_radius) * i / (flank_samples - 1)
        for i in range(flank_samples)
    ]
    points: list[tuple[float, float]] = []
    for tooth in range(gear.teeth):
        center = phase + tooth * pitch
        root_angles = list(model._angle_samples(
            center - pitch / 2.0, center - h_start, DRIVE_ARC_SAMPLES))
        if tooth:
            root_angles = root_angles[1:]
        for angle in root_angles:
            points.append(model._polar(gear.root_radius, angle))
        if flank_start_radius > gear.root_radius + 1e-9:
            points.append(model._polar(flank_start_radius, center - h_start))
        for radius in radii[1:]:
            points.append(model._polar(radius, center - _half_width(gear, radius)))
        for angle in list(model._angle_samples(
                center - h_tip, center + h_tip, DRIVE_ARC_SAMPLES))[1:]:
            points.append(model._polar(gear.tip_radius, angle))
        for radius in reversed(radii[:-1]):
            points.append(model._polar(radius, center + _half_width(gear, radius)))
        if flank_start_radius > gear.root_radius + 1e-9:
            points.append(model._polar(gear.root_radius, center + h_start))
        for angle in list(model._angle_samples(
                center + h_start, center + pitch / 2.0, DRIVE_ARC_SAMPLES))[1:]:
            points.append(model._polar(gear.root_radius, angle))
    return points


def ring_c_gap_outline(index: int, phase: float = C_TOOTH_PHASE,
                       outer_radius: float | None = None) -> list[tuple[float, float]]:
    """CCW polygon of one tooth gap of the external teeth of ring C.

    The gap lies between tooth ``index`` and tooth ``index + 1``.  Its flanks
    are the involutes of both teeth from the root circle to the tip circle
    (R120, the existing wall); beyond the wall the polygon simply continues
    radially, so cutting it leaves the cylindrical wall untouched as the tooth
    tips.
    """
    gear = GEAR_C
    if gear.root_radius < gear.base_radius:
        raise ValueError("Ring C drive teeth: root circle below base circle")
    outer = gear.tip_radius + 0.6 if outer_radius is None else outer_radius
    pitch = 2.0 * math.pi / gear.teeth
    middle = phase + (index + 0.5) * pitch
    radii = [
        gear.root_radius
        + (gear.tip_radius - gear.root_radius) * i / (DRIVE_C_FLANK_SAMPLES - 1)
        for i in range(DRIVE_C_FLANK_SAMPLES)
    ]
    # Angular half width of the GAP at a radius.
    gap_half = [pitch / 2.0 - _half_width(gear, radius) for radius in radii]
    points: list[tuple[float, float]] = []
    points.append(model._polar(outer, middle + gap_half[-1]))
    for radius, half in zip(reversed(radii), reversed(gap_half)):
        points.append(model._polar(radius, middle + half))
    # Root land, positive to negative angle, without repeating its end points.
    for angle in list(model._angle_samples(
            middle + gap_half[0], middle - gap_half[0], 2))[1:-1]:
        points.append(model._polar(gear.root_radius, angle))
    for radius, half in zip(radii, gap_half):
        points.append(model._polar(radius, middle - half))
    points.append(model._polar(outer, middle - gap_half[-1]))
    return points


# ============================================================================
# HEIGHTS (assembly Z, table = 0) AND SIZES
# ============================================================================

# Tooth band on ring C in the local coordinates of the ring: from the top of
# the hidden outer flange to the underside of the 3 mm top plate.  The flange,
# the top plate, the internal teeth, the guide groove and the magnet pockets
# stay exactly as they are.
C_BAND_BOTTOM_LOCAL_Z = model.C_OUTER_FLANGE_THICKNESS
C_BAND_TOP_LOCAL_Z = model.PART_TOP_UNDERSIDE_Z
C_BAND_BOTTOM_Z = model.ASSEMBLY_GEAR_BOTTOM_Z + C_BAND_BOTTOM_LOCAL_Z  # 5.8
C_BAND_TOP_Z = model.ASSEMBLY_GEAR_BOTTOM_Z + C_BAND_TOP_LOCAL_Z  # 9.9

CHASSIS_BOTTOM_Z = model.BASE_THICKNESS  # lies on the base top, z=4.0
CHASSIS_PLATE_THICKNESS = 2.0
CHASSIS_TOP_Z = CHASSIS_BOTTOM_Z + CHASSIS_PLATE_THICKNESS  # 6.0
DRIVE_PAD_HEIGHT = model.SLIDING_CLEARANCE  # 0.4 mm running pads, as on the base
DRIVE_GEAR_BOTTOM_Z = CHASSIS_TOP_Z + DRIVE_PAD_HEIGHT  # 6.4
IDLER_FACE_WIDTH = 3.2
IDLER_TOP_Z = DRIVE_GEAR_BOTTOM_Z + IDLER_FACE_WIDTH  # 9.6

# Bearings use the fit agreed for the model: 0.5 mm diametral clearance.
# The idler bore is wide enough for the frame pin of the base to stay inside
# it while the chassis slides into place (see PIN_SLOT_*).
IDLER_POST_DIAMETER = 9.5
IDLER_BORE_DIAMETER = IDLER_POST_DIAMETER + model.AXLE_BORE_CLEARANCE  # 10.0
IDLER_POST_TOP_Z = IDLER_TOP_Z
IDLER_PAD_OUTER_RADIUS = 6.4
DIAL_AXLE_DIAMETER = model.AXLE_DIAMETER  # 6.0
DIAL_BORE_DIAMETER = DIAL_AXLE_DIAMETER + model.AXLE_BORE_CLEARANCE  # 6.5
DIAL_PAD_RADIUS = 4.8

# Dial: visible face 0.1 mm below the frame top, 0.5 mm visible gap all round
# (the same as between the rings), kept in the cover by a 45 degree flange.
DIAL_FACE_DIAMETER = 36.0
DIAL_FACE_RADIUS = DIAL_FACE_DIAMETER / 2.0
DIAL_TOP_Z = model.ASSEMBLY_TOP_Z - 0.10  # 12.8
DIAL_DISC_BOTTOM_Z = IDLER_TOP_Z + 0.2  # 9.8: the disc runs 0.2 mm above the idler
DIAL_FLANGE_RADIUS = DIAL_FACE_RADIUS + 1.0  # 19.0
DIAL_FLANGE_TOP_Z = 11.0  # the 45 degree cone runs from here up to DIAL_CONE_TOP_Z
DIAL_CONE_TOP_Z = DIAL_FLANGE_TOP_Z + (DIAL_FLANGE_RADIUS - DIAL_FACE_RADIUS)  # 12.0
DIAL_AXLE_TOP_Z = 11.2
DIAL_BORE_TOP_Z = DIAL_AXLE_TOP_Z + 0.4  # blind bore, 1.2 mm roof under the face
DIAL_HEIGHT = DIAL_TOP_Z - DRIVE_GEAR_BOTTOM_Z  # 6.4
CRANK_SOCKET_RADIUS = 11.5  # distance of the crank pin from the dial axis
CRANK_SOCKET_DIAMETER = 5.2
CRANK_SOCKET_DEPTH = 2.4

# Dial V002: no socket and no pin, six ribs on the face to turn it by.  The
# ribs are three bars through the centre: upright flanks, the full height up
# to the rim of the face, a small 45 degree run-in at the foot.
DIAL_RIB_COUNT = 6
DIAL_RIB_HEIGHT = 4.0  # above the dial face
DIAL_RIB_CREST_WIDTH = 3.0
DIAL_RIB_RUN_IN = 1.0  # 45 degree run-in at the foot of each flank
DIAL_RIB_EDGE_BREAK = 0.4  # 45 degree chamfer of the two crest edges

# Crank pin: plugs into the dial, removable.
CRANK_PLUG_DIAMETER = 5.0
CRANK_PLUG_LENGTH = 2.2
CRANK_COLLAR_DIAMETER = 11.0
CRANK_COLLAR_HEIGHT = 1.0
CRANK_GRIP_DIAMETER = 8.0
CRANK_PIN_HEIGHT = 14.0  # above the dial face

# Chassis: a plate under the crank cover that carries both new gears.  It lies
# on the base and is held down by the cover and its two existing M3 screws.
CHASSIS_BAND_INNER_RADIUS = model.C_FLANGE_OUTER_R + 0.5  # 122.5
CHASSIS_BAND_OUTER_RADIUS = 135.5
CHASSIS_EAR_RADIUS = 5.1
CHASSIS_SCREW_HOLE_DIAMETER = 4.0  # loose around the M3 screws, not locating
CHASSIS_CUP_RADIUS = 19.3
CHASSIS_WALL_THICKNESS = 1.8
CHASSIS_WALL_TOP_Z = IDLER_TOP_Z  # 0.2 mm under the dial disc: stops it tilting
CHASSIS_WALL_GAP_HALF_ANGLE = 40.0  # opening for the idler
# Slot for the 45 degree frame pin of the base, open towards ring C.  The pin
# enters it while the chassis slides towards the ring; in the working position
# the closed end of the slot touches the pin, which stops the chassis exactly
# at the nominal centre distance of the idler and ring C.
PIN_SLOT_WIDTH = model.FRAME_PIN_DIAMETER + 0.6  # 4.6
PIN_SLOT_TOP_Z = model.BASE_THICKNESS + model.FRAME_PIN_HEIGHT + 0.4  # 7.4
ASSEMBLY_SLIDE = (IDLER_BORE_DIAMETER - model.FRAME_PIN_DIAMETER) / 2.0 - 0.1  # 2.9

# Cavity of the crank cover.  The cover is printed turned over, so its layers
# are counted from the frame top: the horizontal faces of the cavity are placed
# on 0.2 mm layer boundaries measured from there.
COVER_RECESS_CLEARANCE = 0.3  # around the chassis plate, sideways
COVER_RECESS_TOP_Z = model.ASSEMBLY_TOP_Z - 6.8  # 6.1: 0.1 mm above the plate
COVER_IDLER_POCKET_RADIUS = 11.0
COVER_IDLER_POCKET_TOP_Z = model.ASSEMBLY_TOP_Z - 3.0  # 9.9: 0.3 mm above the idler
COVER_DIAL_POCKET_RADIUS = CHASSIS_CUP_RADIUS + 0.2  # 19.5; locates on the chassis
COVER_DIAL_HOLE_RADIUS = DIAL_FACE_RADIUS + model.VISIBLE_GAP  # 18.5
COVER_DIAL_STEP_Z = model.ASSEMBLY_TOP_Z - 1.0  # 11.9: 1 mm lip above the dial flange
# Wider entry of the recess and of the dial pocket at the underside of the
# cover, so that a widened first layer of the chassis cannot jam in them.
COVER_ENTRY_RELIEF = 0.25
COVER_ENTRY_RELIEF_TOP_Z = model.ASSEMBLY_TOP_Z - 8.4  # 4.5

# Optional test print: a short piece of the new ring C around the diagonal.
TEST_SEGMENT_HALF_ANGLE = 25.0
TEST_SEGMENT_INNER_RADIUS = 112.5  # outside the large idlers (tips at R111.25)

# Corner covers V002: the ends of neighbouring covers lock into each other like
# pieces of a jigsaw puzzle instead of the butt joint of the covers V001, and
# there is no seam between them: each cover reaches the seam axis, so the ends
# of neighbouring covers touch (the covers V001 end 0.2 mm before it, a seam of
# 0.4 mm).  Each cover has a knob on its counter-clockwise end (seen from
# above) and the socket for the knob of its neighbour on the clockwise end, so
# the four covers stay alike and the crank cover still fits any corner.  One
# lock per seam, in the middle of the frame width between the groove for ring
# C and the outer edge, through the full height of the cover.
COVER_V002_SEAM_FILL = model.FRAME_SEAM_GAP / 2.0  # each end of a cover V002 is longer by this
LOCK_RADIUS = (model.FRAME_GROOVE_OUTER_R + model.FRAME_SIDE / 2.0) / 2.0  # 131.2
LOCK_HEAD_DIAMETER = 8.0
LOCK_NECK_WIDTH = 4.5
LOCK_HEAD_OFFSET = 5.5  # centre of the head from the seam axis, into the neighbour
LOCK_FILLET = 0.5  # where the neck meets the head
LOCK_ROOT_FILLET = 1.0  # where the neck leaves the end of its cover
LOCK_CLEARANCE = 0.10  # all around, per side (the frame pins have 0.2)
# Lead-in at the underside edges of the knob and of the socket, like the pin
# bores of the covers; from above nothing of it is seen.
LOCK_LEAD_IN = 0.25
LOCK_LEAD_IN_HEIGHT = 0.40
SKIRT_INNER_X = model.FRAME_SIDE / 2.0 - model.FRAME_SKIRT_WIDTH  # 130: the skirt reaches z=0
LOCK_ROOT_Y = -model.FUSE_OVERLAP  # inside the knob's own cover, which ends on the seam axis


def _bolt_angles() -> tuple[float, float]:
    angles = sorted(math.degrees(math.atan2(y, x)) for x, y in model.FRAME_BOLT_XYS)
    return angles[0], angles[1]


def _cylinder_at(xy: tuple[float, float], radius: float, z0: float, z1: float) -> cq.Workplane:
    return model._disk(radius, z1 - z0, z0).translate((xy[0], xy[1], 0))


def _annular_sector(inner_radius: float, outer_radius: float, angle0: float,
                    angle1: float, z0: float, z1: float) -> cq.Workplane:
    """Ring segment between two polar angles (degrees, span below 180)."""
    ring = model._annulus(inner_radius, outer_radius, z1 - z0, z0)
    span = math.radians(angle1 - angle0)
    reach = outer_radius / math.cos(span / 2.0) + 5.0
    wedge = (cq.Workplane("XY")
             .polyline([(0.0, 0.0), model._xy(reach, angle0), model._xy(reach, angle1)])
             .close().extrude(z1 - z0 + 0.2).translate((0, 0, z0 - 0.1)))
    return ring.intersect(wedge)


# ============================================================================
# PARTS
# ============================================================================

def ring_c_tooth_cutter() -> cq.Workplane:
    """All 198 tooth gaps as one tool, in the local coordinates of ring C."""
    height = C_BAND_TOP_LOCAL_Z - C_BAND_BOTTOM_LOCAL_Z
    gaps = [
        model._extrude_outline(ring_c_gap_outline(index), height)
        .translate((0, 0, C_BAND_BOTTOM_LOCAL_Z)).val()
        for index in range(DRIVE_N_C)
    ]
    return cq.Workplane(obj=cq.Compound.makeCompound(gaps))


def make_ring_c_crank() -> cq.Workplane:
    """Ring C of v001 with external drive teeth cut into its outer wall."""
    return model.make_ring_c().cut(ring_c_tooth_cutter()).clean()


def make_ring_c_test_segment(ring_c: cq.Workplane | None = None) -> cq.Workplane:
    """Short piece of the new ring C for a test print of the tooth mesh."""
    ring = make_ring_c_crank() if ring_c is None else ring_c
    sector = _annular_sector(
        TEST_SEGMENT_INNER_RADIUS, model.C_FLANGE_OUTER_R + 1.0,
        CRANK_ANGLE - TEST_SEGMENT_HALF_ANGLE, CRANK_ANGLE + TEST_SEGMENT_HALF_ANGLE,
        -1.0, model.PART_TOP_Z + 1.0)
    return ring.intersect(sector).clean()


def make_crank_idler() -> cq.Workplane:
    """Idler z=15 between the dial pinion and ring C; Z=0 is its lower face.

    The part is symmetric: both ends of the bore have the lead-in used on the
    idlers of the model, so it does not matter which face is up.
    """
    gear = model._extrude_outline(drive_gear_outline(GEAR_IDLER), IDLER_FACE_WIDTH)
    bore_r = IDLER_BORE_DIAMETER / 2.0
    bore = model._disk(bore_r, IDLER_FACE_WIDTH + 0.2, -0.1)
    lead_bottom = (cq.Workplane("XY").workplane(offset=-0.05).circle(bore_r + 0.30)
                   .workplane(offset=0.55).circle(bore_r).loft(combine=True))
    lead_top = (cq.Workplane("XY").workplane(offset=IDLER_FACE_WIDTH - 0.50)
                .circle(bore_r).workplane(offset=0.55).circle(bore_r + 0.30)
                .loft(combine=True))
    return gear.cut(bore.union(lead_bottom).union(lead_top)).clean()


def _crank_dial_blank() -> cq.Workplane:
    """Pinion z=11, flange disc and blind bore: what both dials have in common."""
    disc_z = DIAL_DISC_BOTTOM_Z - DRIVE_GEAR_BOTTOM_Z
    flange_top = DIAL_FLANGE_TOP_Z - DRIVE_GEAR_BOTTOM_Z
    cone_top = DIAL_CONE_TOP_Z - DRIVE_GEAR_BOTTOM_Z
    pinion = model._extrude_outline(
        drive_gear_outline(GEAR_PINION), disc_z + model.FUSE_OVERLAP)
    profile = [
        (0.0, disc_z),
        (DIAL_FLANGE_RADIUS, disc_z),
        (DIAL_FLANGE_RADIUS, flange_top),
        (DIAL_FACE_RADIUS, cone_top),
        (DIAL_FACE_RADIUS, DIAL_HEIGHT),
        (0.0, DIAL_HEIGHT),
    ]
    disc = (cq.Workplane("XZ").polyline(profile).close()
            .revolve(360.0, (0, 0, 0), (0, 1, 0)))
    bore = model._disk(DIAL_BORE_DIAMETER / 2.0,
                       DIAL_BORE_TOP_Z - DRIVE_GEAR_BOTTOM_Z + 0.1, -0.1)
    return pinion.union(disc).cut(bore)


def make_crank_dial() -> cq.Workplane:
    """Dial V001 with its pinion z=11; Z=0 is the lower face of the pinion.

    Printed face down: the 45 degree flange and the blind bore need no
    supports.  The socket for the crank pin sits opposite the tooth that
    points to the idler in the reference position.
    """
    socket_r = CRANK_SOCKET_DIAMETER / 2.0
    socket = model._disk(socket_r, CRANK_SOCKET_DEPTH + 0.1,
                         DIAL_HEIGHT - CRANK_SOCKET_DEPTH)
    # Lead-in at the face (the print bed side), as on the bores of the idlers.
    socket_lead = (cq.Workplane("XY").workplane(offset=DIAL_HEIGHT - 0.50)
                   .circle(socket_r).workplane(offset=0.55).circle(socket_r + 0.30)
                   .loft(combine=True))
    socket = socket.union(socket_lead).translate((-CRANK_SOCKET_RADIUS, 0, 0))
    return _crank_dial_blank().cut(socket).clean()


def make_crank_dial_ribs() -> cq.Workplane:
    """Dial V002: the dial V001 without the socket, with six ribs on its face.

    Everything below the face is the dial V001, so both dials fit the same
    chassis and cover.  The ribs replace the crank pin: three bars through the
    centre with upright flanks, a 45 degree run-in at the foot and broken
    crest edges.  They keep their full height up to the rim of the face and
    end square on it.  Printed like the dial V001, ribs down: the crests lie
    on the bed and the face between the ribs is printed as a bridge from rib
    to rib.
    """
    half = DIAL_RIB_CREST_WIDTH / 2.0
    flank = [(half + DIAL_RIB_RUN_IN, 0.0), (half, DIAL_RIB_RUN_IN),
             (half, DIAL_RIB_HEIGHT - DIAL_RIB_EDGE_BREAK),
             (half - DIAL_RIB_EDGE_BREAK, DIAL_RIB_HEIGHT)]
    section = flank + [(-y, z) for y, z in reversed(flank)]
    bar = (cq.Workplane("YZ").polyline(section).close()
           .extrude(DIAL_FACE_RADIUS + 2.0, both=True))
    ribs = bar
    for index in range(1, DIAL_RIB_COUNT // 2):
        ribs = ribs.union(bar.rotate((0, 0, 0), (0, 0, 1), index * 360.0 / DIAL_RIB_COUNT))
    ribs = ribs.intersect(model._disk(DIAL_FACE_RADIUS, DIAL_RIB_HEIGHT))
    return _crank_dial_blank().union(ribs.translate((0, 0, DIAL_HEIGHT))).clean()


def make_crank_pin() -> cq.Workplane:
    """Removable crank pin; Z=0 is the dial face it stands on."""
    cone_height = (CRANK_COLLAR_DIAMETER - CRANK_GRIP_DIAMETER) / 2.0
    profile = [
        (0.0, -CRANK_PLUG_LENGTH),
        (CRANK_PLUG_DIAMETER / 2.0 - 0.3, -CRANK_PLUG_LENGTH),
        (CRANK_PLUG_DIAMETER / 2.0, -CRANK_PLUG_LENGTH + 0.3),
        (CRANK_PLUG_DIAMETER / 2.0, 0.0),
        (CRANK_COLLAR_DIAMETER / 2.0, 0.0),
        (CRANK_COLLAR_DIAMETER / 2.0, CRANK_COLLAR_HEIGHT),
        (CRANK_GRIP_DIAMETER / 2.0, CRANK_COLLAR_HEIGHT + cone_height),
        (CRANK_GRIP_DIAMETER / 2.0, CRANK_PIN_HEIGHT - 0.6),
        (CRANK_GRIP_DIAMETER / 2.0 - 0.6, CRANK_PIN_HEIGHT),
        (0.0, CRANK_PIN_HEIGHT),
    ]
    return (cq.Workplane("XZ").polyline(profile).close()
            .revolve(360.0, (0, 0, 0), (0, 1, 0)).clean())


def _chassis_plate(z0: float, z1: float, grow: float = 0.0,
                   inner_radius: float | None = None,
                   with_cup: bool = True) -> cq.Workplane:
    """Outline of the chassis plate as a solid; ``grow`` widens it sideways."""
    angle0, angle1 = _bolt_angles()
    inner = CHASSIS_BAND_INNER_RADIUS if inner_radius is None else inner_radius
    widen = math.degrees(grow / CHASSIS_BAND_INNER_RADIUS)
    plate = _annular_sector(inner, CHASSIS_BAND_OUTER_RADIUS + grow,
                            angle0 - widen, angle1 + widen, z0, z1)
    for xy in model.FRAME_BOLT_XYS:
        plate = plate.union(_cylinder_at(xy, CHASSIS_EAR_RADIUS + grow, z0, z1))
    if with_cup:
        plate = plate.union(_cylinder_at(DIAL_XY, CHASSIS_CUP_RADIUS + grow, z0, z1))
    return plate


def _pin_slot() -> cq.Workplane:
    """Slot for the frame pin, built along +X with the pin axis at the origin."""
    radius = PIN_SLOT_WIDTH / 2.0
    pin_r = model.FRAME_PIN_DIAMETER / 2.0
    end_x = pin_r - radius  # centre of the round end; the end touches the pin
    reach = IDLER_AXIS_RADIUS - CHASSIS_BAND_INNER_RADIUS + 2.0
    z0 = CHASSIS_BOTTOM_Z - 0.1
    height = PIN_SLOT_TOP_Z - z0
    slot = (cq.Workplane("XY").rect(reach + end_x, 2.0 * radius).extrude(height)
            .translate(((end_x - reach) / 2.0, 0, z0)))
    slot = slot.union(model._disk(radius, height, z0).translate((end_x, 0, 0)))
    # Lead-in at the bottom (print bed) edge, as on the pin bores of the covers.
    lead_round = (cq.Workplane("XY").workplane(offset=model.BASE_THICKNESS - model.FUSE_OVERLAP)
                  .center(end_x, 0).circle(radius + 0.25)
                  .workplane(offset=0.40).circle(radius).loft(combine=True))
    lead_straight = (cq.Workplane("YZ")
                     .polyline([(-radius - 0.25, 0.0), (radius + 0.25, 0.0),
                                (radius, 0.40), (-radius, 0.40)]).close()
                     .extrude(reach + end_x)
                     .translate((-reach, 0, model.BASE_THICKNESS - model.FUSE_OVERLAP)))
    return slot.union(lead_round).union(lead_straight)


def make_crank_chassis() -> cq.Workplane:
    """Plate with the idler post and the dial axle, in assembly coordinates."""
    overlap = model.FUSE_OVERLAP
    part = _chassis_plate(CHASSIS_BOTTOM_Z, CHASSIS_TOP_Z)

    # Idler post with its running pad (the pad only where the plate is).
    post_r = IDLER_POST_DIAMETER / 2.0
    post = _cylinder_at(IDLER_XY, post_r, CHASSIS_TOP_Z - overlap, IDLER_POST_TOP_Z)
    post = post.faces(">Z").edges().chamfer(0.40)
    idler_pad = model._annulus(
        post_r - 0.5, IDLER_PAD_OUTER_RADIUS, DRIVE_PAD_HEIGHT + overlap,
        CHASSIS_TOP_Z - overlap).translate((IDLER_XY[0], IDLER_XY[1], 0))
    idler_pad = idler_pad.intersect(
        _chassis_plate(CHASSIS_BOTTOM_Z, DRIVE_GEAR_BOTTOM_Z + 1.0))
    part = part.union(post).union(idler_pad)

    # Dial axle with its running pad; top chamfered like the axles of the base.
    straight_top = DIAL_AXLE_TOP_Z - model.AXLE_TOP_CHAMFER_HEIGHT
    axle = _cylinder_at(DIAL_XY, DIAL_AXLE_DIAMETER / 2.0,
                        CHASSIS_TOP_Z - overlap, straight_top)
    axle_top = (cq.Workplane("XY").center(*DIAL_XY)
                .workplane(offset=straight_top - overlap)
                .circle(DIAL_AXLE_DIAMETER / 2.0)
                .workplane(offset=model.AXLE_TOP_CHAMFER_HEIGHT + overlap)
                .circle(DIAL_AXLE_DIAMETER / 2.0 - 0.60).loft(combine=True))
    dial_pad = _cylinder_at(DIAL_XY, DIAL_PAD_RADIUS, CHASSIS_TOP_Z - overlap,
                            DRIVE_GEAR_BOTTOM_Z)
    part = part.union(axle).union(axle_top).union(dial_pad)

    # C-shaped wall under the rim of the dial, open towards the idler.  Its
    # outer face centres the chassis in the dial pocket of the cover.
    wall = model._annulus(
        CHASSIS_CUP_RADIUS - CHASSIS_WALL_THICKNESS, CHASSIS_CUP_RADIUS,
        CHASSIS_WALL_TOP_Z - CHASSIS_TOP_Z + overlap, CHASSIS_TOP_Z - overlap)
    wall = wall.faces(">Z").edges(cq.selectors.RadiusNthSelector(1)).chamfer(0.40)
    reach = (CHASSIS_CUP_RADIUS + 5.0) / math.cos(math.radians(CHASSIS_WALL_GAP_HALF_ANGLE))
    gap = (cq.Workplane("XY")
           .polyline([(0.0, 0.0), model._xy(reach, -CHASSIS_WALL_GAP_HALF_ANGLE),
                      model._xy(reach, CHASSIS_WALL_GAP_HALF_ANGLE)])
           .close().extrude(CHASSIS_WALL_TOP_Z - CHASSIS_TOP_Z + 0.4)
           .translate((0, 0, CHASSIS_TOP_Z - 0.2)))
    wall = wall.cut(gap).rotate((0, 0, 0), (0, 0, 1), CRANK_ANGLE + 180.0)
    part = part.union(wall.translate((DIAL_XY[0], DIAL_XY[1], 0)))

    # Slot for the frame pin of the base, through the plate and into the post.
    slot = _pin_slot().rotate((0, 0, 0), (0, 0, 1), CRANK_ANGLE)
    part = part.cut(slot.translate((IDLER_XY[0], IDLER_XY[1], 0)))

    # Clearance holes for the two existing frame screws.
    for xy in model.FRAME_BOLT_XYS:
        part = part.cut(_cylinder_at(xy, CHASSIS_SCREW_HOLE_DIAMETER / 2.0,
                                     CHASSIS_BOTTOM_Z - 0.1, CHASSIS_TOP_Z + 0.1))
    return part.clean()


def crank_cover_cavity() -> cq.Workplane:
    """Everything removed from the standard corner cover for the crank drive."""
    floor = model.BASE_THICKNESS - 0.1
    # Recess for the chassis plate, open towards the groove of ring C.
    cavity = _chassis_plate(floor, COVER_RECESS_TOP_Z, grow=COVER_RECESS_CLEARANCE,
                            inner_radius=model.R_C_OUTER, with_cup=False)
    # Idler pocket; it also opens the capture lip so the idler reaches ring C.
    # The 45 degree pin bore of the standard cover lies inside it.
    cavity = cavity.union(_cylinder_at(
        IDLER_XY, COVER_IDLER_POCKET_RADIUS, floor, COVER_IDLER_POCKET_TOP_Z))
    # Dial pocket and the visible hole with its retaining step.
    cavity = cavity.union(_cylinder_at(
        DIAL_XY, COVER_DIAL_POCKET_RADIUS, floor, COVER_DIAL_STEP_Z))
    cavity = cavity.union(_cylinder_at(
        DIAL_XY, COVER_DIAL_HOLE_RADIUS, COVER_DIAL_STEP_Z - model.FUSE_OVERLAP,
        model.ASSEMBLY_TOP_Z + 0.1))
    # Wider entry at the underside.
    cavity = cavity.union(_chassis_plate(
        floor, COVER_ENTRY_RELIEF_TOP_Z, grow=COVER_RECESS_CLEARANCE + COVER_ENTRY_RELIEF,
        inner_radius=model.R_C_OUTER, with_cup=False))
    cavity = cavity.union(_cylinder_at(
        DIAL_XY, COVER_DIAL_POCKET_RADIUS + COVER_ENTRY_RELIEF, floor,
        COVER_ENTRY_RELIEF_TOP_Z))
    return cavity


def make_corner_cover_crank() -> cq.Workplane:
    """Corner cover of v001 with the cavity and the dial hole of the crank.

    The 20 and 70 degree frame pin bores, both screw holes, the marks and the
    skirts are those of the standard cover; the 45 degree bore falls into the
    idler pocket (its pin stops the chassis instead).
    """
    return model.make_corner_cover().cut(crank_cover_cavity()).clean()


def _lock_profile(grow: float, z: float = 0.0) -> cq.Workplane:
    """Plan of the puzzle lock on the seam along +X, reaching into y > 0.

    The cover the knob grows from lies in y < 0 and ends on the seam axis
    y = 0, where the end of the neighbouring cover touches it.  One closed
    wire on the plane at height ``z``: the two root fillets where the neck
    leaves the end of its cover, the neck, the two fillets at the head and the
    round head, closed by a line at y = LOCK_ROOT_Y inside that cover.

    ``grow`` = 0 gives the knob.  ``grow`` > 0 gives the socket: the knob
    offset evenly and exactly by ``grow`` all around, also at the mouth, where
    the corners of the neighbour are rounded.  ``grow`` < 0 narrows the knob
    for the lead-in at its underside: head, neck and head fillets are offset
    evenly, and the root fillets still start where the knob leaves the end
    face, so the lead-in runs out there.  The centres of the head and of the
    head fillets stay where they are for every ``grow``.
    """
    x0, e = LOCK_RADIUS, LOCK_HEAD_OFFSET
    head = LOCK_HEAD_DIAMETER / 2.0 + grow
    half = LOCK_NECK_WIDTH / 2.0 + grow
    fillet = LOCK_FILLET - grow
    side = LOCK_NECK_WIDTH / 2.0 + LOCK_FILLET  # head fillet centres from the lock axis
    fy = e - math.sqrt((LOCK_HEAD_DIAMETER / 2.0 + LOCK_FILLET) ** 2 - side ** 2)
    phi = math.atan2(e - fy, side)  # the head fillet arcs turn by this angle
    foot = LOCK_NECK_WIDTH / 2.0 + LOCK_ROOT_FILLET  # root fillets meet the end face here
    diagonal = math.sqrt(0.5)

    def head_fillet(sign: float, angle: float) -> tuple[float, float]:
        """Point of a head fillet on the side ``sign`` (-1 left, +1 right)."""
        return (x0 + sign * (side - fillet * math.cos(angle)), fy + fillet * math.sin(angle))

    def at(sign: float, dx: float, y: float) -> tuple[float, float]:
        """Point ``dx`` from the lock axis on the side ``sign``."""
        return (x0 + sign * dx, y)

    def root_fillet(wire: cq.Workplane, sign: float, up: bool) -> cq.Workplane:
        """Root fillet on the side ``sign``, from the end face to the neck or back."""
        if grow <= 0.0:
            radius = LOCK_ROOT_FILLET - grow  # centre (x0 -/+ foot, radius)
            points = [at(sign, foot, 0.0),
                      at(sign, foot - radius * diagonal, radius * (1.0 - diagonal)),
                      at(sign, half, radius)]
            if not up:
                points.reverse()
            return wire.threePointArc(points[1], points[2])
        # Around the point where the root fillet meets the end face (radius
        # grow), then around the centre of the root fillet (its radius less grow).
        small = [at(sign, foot + grow, 0.0),
                 at(sign, foot + grow * diagonal, grow * diagonal),
                 at(sign, foot, grow)]
        large = [at(sign, foot, grow),
                 at(sign, foot - (LOCK_ROOT_FILLET - grow) * diagonal,
                    LOCK_ROOT_FILLET - (LOCK_ROOT_FILLET - grow) * diagonal),
                 at(sign, half, LOCK_ROOT_FILLET)]
        if up:
            return (wire.threePointArc(small[1], small[2])
                    .threePointArc(large[1], large[2]))
        return (wire.threePointArc(large[1], large[0])
                .threePointArc(small[1], small[0]))

    outer = foot + max(grow, 0.0)  # where the outline meets the end face
    wire = (cq.Workplane("XY", origin=(0, 0, z))
            .moveTo(*at(-1.0, outer, LOCK_ROOT_Y))
            .lineTo(*at(-1.0, outer, 0.0)))
    wire = root_fillet(wire, -1.0, up=True)
    wire = (wire.lineTo(*at(-1.0, half, fy))
            .threePointArc(head_fillet(-1.0, phi / 2.0), head_fillet(-1.0, phi))
            .threePointArc((x0, e + head), head_fillet(1.0, phi))
            .threePointArc(head_fillet(1.0, phi / 2.0), at(1.0, half, fy))
            .lineTo(*at(1.0, half, LOCK_ROOT_FILLET if grow > 0.0
                        else LOCK_ROOT_FILLET - grow)))
    wire = root_fillet(wire, 1.0, up=False)
    return wire.lineTo(*at(1.0, outer, LOCK_ROOT_Y)).close()


def _lock_prism(grow: float, z0: float, z1: float) -> cq.Workplane:
    return _lock_profile(grow, z0).extrude(z1 - z0)


def _lock_taper(grow0: float, grow1: float, z0: float) -> cq.Workplane:
    """Ruled solid from the outline ``grow0`` at z0 to ``grow1`` at the lead-in top."""
    wires = [_lock_profile(grow0, z0).val(),
             _lock_profile(grow1, z0 + LOCK_LEAD_IN_HEIGHT).val()]
    return cq.Workplane("XY").add(cq.Solid.makeLoft(wires, True))


def _skirt_side(inner: bool) -> cq.Workplane:
    """Half-space (as a big box) inside or outside the inner face of the skirt."""
    x0, x1 = (100.0, SKIRT_INNER_X) if inner else (SKIRT_INNER_X, 160.0)
    return (cq.Workplane("XY").box(x1 - x0, 60.0, 30.0, centered=False)
            .translate((x0, -30.0, -10.0)))


def make_lock_knob() -> cq.Workplane:
    """Knob of the puzzle lock on the seam along +X (the cover it belongs to lies in y < 0).

    Full height of the cover: z = 4 to 12.9 where the cover lies on the base,
    and down to the table (z = 0) where it is over the outer skirt.  The
    underside edges get the lead-in.  Each of the two parts is the lead-in
    and the prism above it, joined on their common face: the root fillets of
    both meet the end face of the cover in the same line, so overlapping
    them would leave slivers there.
    """
    def part(bottom: float, inner: bool) -> cq.Workplane:
        lift = bottom + LOCK_LEAD_IN_HEIGHT
        taper = _lock_taper(-LOCK_LEAD_IN, 0.0, bottom)
        prism = _lock_prism(0.0, lift, model.ASSEMBLY_TOP_Z)
        return taper.union(prism, glue=True).intersect(_skirt_side(inner))

    return part(model.BASE_THICKNESS, inner=True).union(part(0.0, inner=False)).clean()


def make_lock_socket() -> cq.Workplane:
    """Cutter of the socket on the seam along +X (the cover it is cut from lies in y > 0).

    Through the whole cover, the knob plus the clearance all around; the
    underside edges (z = 4 inside the skirt, z = 0 over it) get the lead-in.
    """
    grow = LOCK_CLEARANCE
    cut = _lock_prism(grow, -0.1, model.ASSEMBLY_TOP_Z + 0.1)
    for z0, inner in ((model.BASE_THICKNESS, True), (0.0, False)):
        widening = (_lock_taper(grow + LOCK_LEAD_IN, grow, z0)
                    .union(_lock_prism(grow + LOCK_LEAD_IN, z0 - 0.1, z0 + model.FUSE_OVERLAP))
                    .intersect(_skirt_side(inner)))
        cut = cut.union(widening)
    return cut.clean()


def cover_seam_fill(along_x: bool = True) -> cq.Workplane:
    """What a cover V002 has more than a cover V001 at one end, without the lock.

    The 0.2 mm between the seam axis and the end of the cover V001, with the
    section of that end: body on the base, capture lip over ring C, and the
    outer skirt down to the table.  ``along_x`` gives the end at the seam
    along +X (y from 0 to 0.2), otherwise the end at the seam along +Y.  The
    fill reaches FUSE_OVERLAP into the cover V001.
    """
    width = COVER_V002_SEAM_FILL + model.FUSE_OVERLAP
    side = model.FRAME_SIDE / 2.0

    def strip(start: float, z0: float, z1: float, inner_radius: float = 0.0) -> cq.Workplane:
        length = side - start
        size, at = ((length, width), (start, 0.0)) if along_x else ((width, length), (0.0, start))
        block = (cq.Workplane("XY").box(*size, z1 - z0, centered=False)
                 .translate((at[0], at[1], z0)))
        if inner_radius:
            block = block.cut(model._disk(inner_radius, z1 - z0 + 0.2, z0 - 0.1))
        return block

    body = strip(0.0, model.BASE_THICKNESS, model.ASSEMBLY_TOP_Z, model.FRAME_GROOVE_OUTER_R)
    capture = strip(0.0, model.FRAME_LIP_BOTTOM_Z, model.ASSEMBLY_TOP_Z, model.FRAME_INNER_R)
    skirt = strip(SKIRT_INNER_X, 0.0, model.BASE_THICKNESS + model.FUSE_OVERLAP)
    return body.union(capture).union(skirt)


def make_corner_cover_v002() -> cq.Workplane:
    """Corner cover V002: the cover of v001 up to the seam axes, with the puzzle lock.

    Both ends reach the seam axes, so neighbouring covers V002 touch.  The
    knob sits on the counter-clockwise end (the +Y seam, reaching into the
    neighbour at x < 0), the socket on the clockwise end (the +X seam).  The
    rest of the cover is the cover of v001.
    """
    knob = make_lock_knob().rotate((0, 0, 0), (0, 0, 1), 90.0)
    return (model.make_corner_cover()
            .union(cover_seam_fill(along_x=True)).union(cover_seam_fill(along_x=False))
            .union(knob).cut(make_lock_socket()).clean())


def make_corner_cover_crank_v002() -> cq.Workplane:
    """Crank cover V002: the cover V002 with the cavity of the crank drive."""
    return make_corner_cover_v002().cut(crank_cover_cavity()).clean()


def make_crank_parts() -> dict[str, cq.Workplane]:
    ring_c = make_ring_c_crank()
    return {
        "ring_C": ring_c,
        "corner_cover_crank_v001": make_corner_cover_crank(),
        "corner_cover_v002": make_corner_cover_v002(),
        "corner_cover_crank_v002": make_corner_cover_crank_v002(),
        "crank_chassis": make_crank_chassis(),
        "crank_idler": make_crank_idler(),
        "crank_dial_v001": make_crank_dial(),
        "crank_dial_v002": make_crank_dial_ribs(),
        "crank_pin": make_crank_pin(),
        "ring_C_test_segment": make_ring_c_test_segment(ring_c),
    }


# Parts printed with their visible (or flat) face on the bed, i.e. turned over.
PRINT_FLIPPED = {"ring_C", "ring_C_test_segment", "corner_cover_crank_v001",
                 "corner_cover_v002", "corner_cover_crank_v002",
                 "crank_dial_v001", "crank_dial_v002", "crank_pin"}


def print_orientation(name: str, shape: cq.Workplane) -> cq.Workplane:
    if name in PRINT_FLIPPED:
        shape = shape.rotate((0, 0, 0), (1, 0, 0), 180.0)
    return model._normalize_min_z(shape)


def dial_placement(turn_degrees: float = 0.0) -> tuple[float, float, float, float]:
    """(angle, x, y, z) of the dial in the assembly after turning it by an angle."""
    return (DIAL_ASSEMBLY_ANGLE + turn_degrees, DIAL_XY[0], DIAL_XY[1],
            DRIVE_GEAR_BOTTOM_Z)


def idler_placement(dial_turn_degrees: float = 0.0) -> tuple[float, float, float, float]:
    return (IDLER_ASSEMBLY_ANGLE - dial_turn_degrees * DRIVE_N_PINION / DRIVE_N_IDLER,
            IDLER_XY[0], IDLER_XY[1], DRIVE_GEAR_BOTTOM_Z)


def ring_c_turn(dial_turn_degrees: float = 0.0) -> float:
    """Rotation of ring C caused by turning the dial (same sense as the dial)."""
    return dial_turn_degrees * DRIVE_N_PINION / DRIVE_N_C
