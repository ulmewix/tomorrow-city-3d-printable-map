#!/usr/bin/env python3
"""Independent horizontal-section intersection test of the exported STL set.

Uses the actual triangle meshes, inverse print transforms, all 21 plastic
instances, and ten simplified fastener envelopes. This is a sampled nominal
geometric test, NOT a proof of physical tolerances, strength, or thread fit.
Dynamic involute contact is checked separately by the main generator.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
from shapely import affinity
from shapely.geometry import Polygon, GeometryCollection
import trimesh

import city_of_tomorrow as model

ROOT = Path(__file__).resolve().parents[1]
LEVELS = (0.20, 1.20, 2.35, 2.70, 4.10, 4.50, 5.20, 5.85, 6.00, 6.30,
          7.50, 9.50, 10.40, 11.15, 11.50, 12.50)
AREA_TOLERANCE = 1e-4
# Sloučená first_version/: hranatá základna je uložená jako base_square.*.
EXPORT_FILE_NAMES = {"base": "base_square"}


def load(name: str) -> trimesh.Trimesh:
    mesh = trimesh.load_mesh(ROOT / "exports" / f"{EXPORT_FILE_NAMES.get(name, name)}.stl", process=True)
    return mesh.to_mesh() if isinstance(mesh, trimesh.Scene) else mesh


def place(mesh, angle=0.0, x=0.0, y=0.0, z=0.0):
    moved = mesh.copy()
    moved.apply_transform(trimesh.transformations.rotation_matrix(
        math.radians(angle), [0,0,1]))
    moved.apply_translation([x,y,z])
    return moved


def components():
    result = [("base", load("base")), ("center_retainer", load("center_retainer"))]
    for name in ("ring_A", "ring_B", "ring_C", "corner_cover"):
        mesh = load(name)
        top = model.ASSEMBLY_TOP_Z if name == "corner_cover" else model.PART_TOP_Z
        inverse = np.array([[1,0,0,0],[0,-1,0,0],[0,0,-1,top],[0,0,0,1]], dtype=float)
        mesh.apply_transform(inverse)
        if name == "corner_cover":
            result.extend((f"corner_cover_{n+1}", place(mesh, angle=90*n)) for n in range(4))
        else:
            result.append((name, place(mesh, z=model.ASSEMBLY_GEAR_BOTTOM_Z)))
    for name, angles, radius, teeth in (
        ("idler_small", model.SMALL_IDLER_ANGLES, model.R_SMALL_IDLER_CENTERS, model.N_AB_IDLER),
        ("idler_large", model.LARGE_IDLER_ANGLES, model.R_LARGE_IDLER_CENTERS, model.N_BC_IDLER)):
        master = load(name)
        for n, angle in enumerate(angles):
            x,y = model._xy(radius, angle)
            result.append((f"{name}_{n+1}", place(master, 180/teeth,x,y,model.ASSEMBLY_GEAR_BOTTOM_Z)))
    for name, wp, _ in model.hardware_components():
        vertices, faces = wp.val().tessellate(0.015)
        mesh = trimesh.Trimesh(vertices=[[v.x,v.y,v.z] for v in vertices], faces=faces, process=True)
        result.append((name, mesh))
    return result


def section(mesh, level):
    path = mesh.section(plane_origin=[0,0,level], plane_normal=[0,0,1])
    geometry = GeometryCollection()
    if path is None:
        return geometry
    for loop in path.discrete:
        if len(loop) < 4 or not np.allclose(loop[0], loop[-1], atol=1e-6):
            raise ValueError("Open section loop in a supposedly watertight STL")
        polygon = Polygon(loop[:,:2])
        if not polygon.is_valid:
            polygon = polygon.buffer(0)
        # Even-odd nesting handles bore holes, magnet holes, and annuli.
        geometry = geometry.symmetric_difference(polygon)
    return geometry


def main() -> int:
    parts = components()
    checks, failures, maximum = 0, [], 0.0
    for level in LEVELS:
        print(f"Checking assembly section Z={level:.2f} mm", flush=True)
        slices = [(name, section(mesh,level)) for name,mesh in parts]
        for n, (name, geom) in enumerate(slices):
            if geom.is_empty:
                continue
            for other_name, other in slices[n+1:]:
                if other.is_empty:
                    continue
                checks += 1
                area = geom.intersection(other).area
                maximum = max(maximum, area)
                if area > AREA_TOLERANCE:
                    failures.append({"z_mm": level,"pair":[name,other_name],"area_mm2":area})
    # Lips, flanges, and connectors are axisymmetric. Additional rotations
    # check non-axisymmetric openings of the upper plates in critical levels.
    # Above the 9.4 mm idler top; tooth motion below is tested by the main
    # kinematic sweep, not by holding idlers fixed while turning their gears.
    upper_levels = (9.50, 10.40, 11.15, 11.50, 12.50)
    for level in upper_levels:
        slices = [(name,section(mesh,level)) for name,mesh in parts]
        for q_c in (1.17, 7.9, 19.3, 43.1, 89.7, 137.5, 213.2, 317.6):
            transformed = []
            for name, geom in slices:
                angle = {"ring_A":4*q_c,"ring_B":-2*q_c,"ring_C":q_c}.get(name,0)
                # The retainer and centre fasteners rotate with A.
                if name in ("center_retainer","center_M3_nut","center_M3x8_countersunk"):
                    angle = 4*q_c
                transformed.append((name, affinity.rotate(geom, angle, origin=(0,0))))
            for n, (name,geom) in enumerate(transformed):
                if geom.is_empty:
                    continue
                for other_name, other in transformed[n+1:]:
                    if other.is_empty:
                        continue
                    checks += 1
                    area = geom.intersection(other).area
                    maximum = max(maximum, area)
                    if area > AREA_TOLERANCE:
                        failures.append({"z_mm":level,"C_deg":q_c,"pair":[name,other_name],"area_mm2":area})
    report = {"all_checks_passed":not failures,"plastic_instances":21,
              "fastener_envelopes":len(model.hardware_components()),
              "sampled_section_levels_mm":LEVELS,"upper_plate_rotation_samples":8,
              "pairwise_intersection_tests":checks,"area_tolerance_mm2":AREA_TOLERANCE,
              "maximum_overlap_area_mm2":maximum,"failures":failures,
              "limits":"Sampled STL sections and nominal fastener envelopes only; no strength or physical print validation"}
    (ROOT/"reports"/"assembly_sections.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps({"all_checks_passed":not failures,"tests":checks,"max_area":maximum,"failures":failures[:10]},indent=2))
    return 0 if not failures else 2


if __name__ == "__main__":
    raise SystemExit(main())
