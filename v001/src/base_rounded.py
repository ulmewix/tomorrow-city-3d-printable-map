#!/usr/bin/env python3
"""Only the base perimeter changes; all functional geometry is inherited from the square base.

The companion reference_model.py is a byte-identical frozen copy of the
original model generator. No ring, idler or cover is regenerated. Guide, axle, pin and
hole geometry is inherited unchanged. The outline tools act at Z=0..4 only.
Run build_and_verify.py to export just base_circle.step and base_circle.stl.
"""
from __future__ import annotations
import math
import cadquery as cq
import reference_model as ref

# The overall dimensions and all mounting coordinates are fixed by the square base.
# A circular cap clipped by the original 248mm square gives a nearly circular
# convex outline while retaining every original locating pin and M3 mount.
# A smaller cap would compromise the prescribed 2.4mm nut-pocket side wall.
# This is the radius from the city centre, not a fillet radius at each corner.
OUTLINE_RADIUS = 136.5
MINIMUM_NUT_SIDE_WALL = 2.4


def original_blank() -> cq.Workplane:
    blank = ref._extrude_outline(ref._base_outline(), ref.BASE_THICKNESS)
    h=ref.BASE_SIDE/2.0; w=ref.BASE_CORNER_NOTCH
    notch=(cq.Workplane("XY").rect(w+0.2,w+0.2).extrude(ref.BASE_THICKNESS+0.2)
           .translate((h-w/2.0+0.1,h-w/2.0+0.1,-0.1)))
    for q in range(4):
        blank=blank.cut(notch.rotate((0,0,0),(0,0,1),90*q))
    return blank.clean()


def rounded_blank() -> cq.Workplane:
    if not ref.BASE_SIDE/2.0 < OUTLINE_RADIUS < ref.BASE_SIDE/math.sqrt(2.0):
        raise ValueError("Outline radius must clip corners and retain all four sides")
    minimum = max(math.hypot(x,y) for x,y in ref.FRAME_BOLT_XYS)
    minimum += ref.M3_NUT_POCKET_AF/math.sqrt(3.0) + MINIMUM_NUT_SIDE_WALL
    if OUTLINE_RADIUS < minimum:
        raise ValueError("Outline would leave insufficient material around the M3 nut pockets")
    square=cq.Workplane("XY").rect(ref.BASE_SIDE,ref.BASE_SIDE).extrude(ref.BASE_THICKNESS)
    return square.intersect(ref._disk(OUTLINE_RADIUS,ref.BASE_THICKNESS)).clean()


def make_base() -> tuple[cq.Workplane,cq.Workplane]:
    original=ref.make_base()
    old_blank=original_blank()
    new_blank=rounded_blank()
    removed=old_blank.cut(new_blank)
    added=new_blank.cut(old_blank)
    # Replace the old outline, including the square notches, with a continuous
    # convex outline. Small restored wedges occupy only the former cutouts;
    # there are no holes/pins/rails of the square base in those wedges.
    updated=original.cut(removed).union(added).clean()
    return original,updated


def outline_points(samples_per_corner:int=120) -> list[tuple[float,float]]:
    from shapely.geometry import Polygon, box
    count=4*samples_per_corner
    points=[(OUTLINE_RADIUS*math.cos(2*math.pi*i/count),
             OUTLINE_RADIUS*math.sin(2*math.pi*i/count)) for i in range(count)]
    h=ref.BASE_SIDE/2
    return list(Polygon(points).intersection(box(-h,-h,h,h)).exterior.coords)
