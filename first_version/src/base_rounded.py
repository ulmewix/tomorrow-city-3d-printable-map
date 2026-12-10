#!/usr/bin/env python3
"""Only the V6 base perimeter changes; all functional geometry is inherited.

The companion v6_reference_model.py is byte-identical to the source from the
published V6 ZIP. No ring, idler or cover is regenerated. Guide, axle, pin and
hole geometry is inherited unchanged. The outline tools act at Z=0..4 only.
Run build_and_verify.py to export just base_circle.step and base_circle.stl.
"""
from __future__ import annotations
import math
import cadquery as cq
import v6_reference_model as v6

# The overall dimensions and all mounting coordinates are fixed by V6.
# A circular cap clipped by the original 248mm square gives a nearly circular
# convex outline while retaining every original locating pin and M3 mount.
# A smaller cap would compromise the prescribed 2.4mm nut-pocket side wall.
# This is the radius from the city centre, not a fillet radius at each corner.
OUTLINE_RADIUS = 136.5
MINIMUM_NUT_SIDE_WALL = 2.4


def original_blank() -> cq.Workplane:
    blank = v6._extrude_outline(v6._base_outline(), v6.BASE_THICKNESS)
    h=v6.BASE_SIDE/2.0; w=v6.BASE_CORNER_NOTCH
    notch=(cq.Workplane("XY").rect(w+0.2,w+0.2).extrude(v6.BASE_THICKNESS+0.2)
           .translate((h-w/2.0+0.1,h-w/2.0+0.1,-0.1)))
    for q in range(4):
        blank=blank.cut(notch.rotate((0,0,0),(0,0,1),90*q))
    return blank.clean()


def rounded_blank() -> cq.Workplane:
    if not v6.BASE_SIDE/2.0 < OUTLINE_RADIUS < v6.BASE_SIDE/math.sqrt(2.0):
        raise ValueError("Outline radius must clip corners and retain all four sides")
    minimum = max(math.hypot(x,y) for x,y in v6.FRAME_BOLT_XYS)
    minimum += v6.M3_NUT_POCKET_AF/math.sqrt(3.0) + MINIMUM_NUT_SIDE_WALL
    if OUTLINE_RADIUS < minimum:
        raise ValueError("Outline would leave insufficient material around the M3 nut pockets")
    square=cq.Workplane("XY").rect(v6.BASE_SIDE,v6.BASE_SIDE).extrude(v6.BASE_THICKNESS)
    return square.intersect(v6._disk(OUTLINE_RADIUS,v6.BASE_THICKNESS)).clean()


def make_base() -> tuple[cq.Workplane,cq.Workplane]:
    original=v6.make_base()
    old_blank=original_blank()
    new_blank=rounded_blank()
    removed=old_blank.cut(new_blank)
    added=new_blank.cut(old_blank)
    # Replace the old outline, including the square notches, with a continuous
    # convex outline. Small restored wedges occupy only the former cutouts;
    # there are no V6 holes/pins/rails in those wedges.
    updated=original.cut(removed).union(added).clean()
    return original,updated


def outline_points(samples_per_corner:int=120) -> list[tuple[float,float]]:
    from shapely.geometry import Polygon, box
    count=4*samples_per_corner
    points=[(OUTLINE_RADIUS*math.cos(2*math.pi*i/count),
             OUTLINE_RADIUS*math.sin(2*math.pi*i/count)) for i in range(count)]
    h=v6.BASE_SIDE/2
    return list(Polygon(points).intersection(box(-h,-h,h,h)).exterior.coords)
