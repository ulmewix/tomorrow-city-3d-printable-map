#!/usr/bin/env python3
"""Audit v001 against the previous working version: only base cutouts and matching mount holes.

First run: --reference-dir /path/to/previous/version
Later runs use the bundled immutable baseline captured from that version.
Checks all unaffected function ASTs, parameters and twelve export file hashes.
Sampled actual STL sections must differ only within the authorized regions;
additional geometry probes verify complete cutouts and concentric mount bores.
"""
from __future__ import annotations
import argparse
import ast
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys

import numpy as np
from shapely import affinity, from_wkb
from shapely.geometry import Point, box
from shapely.ops import unary_union
import trimesh

import city_of_tomorrow as model
from verify_assembly_sections import section

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT/"reports"/"scope_baseline.json"
UNCHANGED = ("ring_A","ring_B","ring_C","idler_small","idler_large","center_retainer")
EXCEPTED_FUNCTIONS = {"make_base","make_corner_cover","hardware_components","verify_model","write_markdown_report"}
EXCEPTED_CONSTANTS = {"BASE_CORNER_NOTCH","FRAME_BOLT_XY","FRAME_BOLT_XYS"}
LEVELS = {"base":(0.20,1.20,2.35,2.70,3.50,4.10,4.50,5.20,7.50,9.50),
          "corner_cover":(2.70,4.10,5.20,6.30,9.50,10.40,11.50,12.50)}
AREA_TOLERANCE = 0.02
REFERENCE_SHA256 = "820d69794f07dea85c96678bafcd1c3750dac9d6b6047a695b41db5452124c56"
# v001: hranatá základna je uložená jako base_square.*.
# Referenční předchozí verze (--reference-dir) má původní názvy.
EXPORT_FILE_NAMES = {"base": "base_square"}


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def protected_source(module):
    tree = ast.parse(Path(module.__file__).read_text(encoding="utf-8"))
    functions = {n.name:hashlib.sha256(ast.dump(n,include_attributes=False).encode()).hexdigest()
                 for n in tree.body if isinstance(n,ast.FunctionDef) and n.name not in EXCEPTED_FUNCTIONS}
    constants = {n:v for n,v in vars(module).items() if n.isupper() and n not in EXCEPTED_CONSTANTS
                 and isinstance(v,(int,float,tuple))}
    return json.loads(json.dumps({"functions":functions,"constants":constants}))


def assembly_mesh(root,name,file_name=None):
    mesh = trimesh.load_mesh(root/"exports"/f"{file_name or name}.stl",process=True)
    if name=="corner_cover":
        mesh.apply_transform(np.array([[1,0,0,0],[0,-1,0,0],[0,0,-1,model.ASSEMBLY_TOP_Z],
                                       [0,0,0,1]],dtype=float))
    return mesh


def create_baseline(root):
    spec = importlib.util.spec_from_file_location("city_previous_reference",root/"src"/"city_of_tomorrow.py")
    reference = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = reference
    spec.loader.exec_module(reference)
    baseline = {"reference_zip_sha256":REFERENCE_SHA256,
                "reference_model_source_sha256":digest(root/"src"/"city_of_tomorrow.py"),
                "protected_source":protected_source(reference),
                "old_bolt_xy":reference.FRAME_BOLT_XY,
                "export_sha256":{f"{n}.{ext}":digest(root/"exports"/f"{n}.{ext}")
                                 for n in UNCHANGED for ext in ("step","stl")},
                "sections":{}}
    for name,levels in LEVELS.items():
        mesh = assembly_mesh(root,name)
        baseline["sections"][name] = {str(z):section(mesh,z).wkb_hex for z in levels}
    BASELINE.write_text(json.dumps(baseline,indent=2),encoding="utf-8")
    return baseline


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reference-dir",type=Path)
    args = parser.parse_args()
    baseline = create_baseline(args.reference_dir) if args.reference_dir else json.loads(BASELINE.read_text())
    checks = []
    def record(name,passed,value):
        checks.append({"name":name,"passed":bool(passed),"value":value})
    current = protected_source(model)
    record("all_unaffected_functions_and_parameters_identical",current==baseline["protected_source"],
           {"functions":len(current["functions"]),"parameters":len(current["constants"])})
    for name,expected in baseline["export_sha256"].items():
        actual = digest(ROOT/"exports"/name)
        record(f"byte_identical_{name}",actual==expected,actual)

    h=model.BASE_SIDE/2; w=model.BASE_CORNER_NOTCH
    notch = box(h-w,h-w,h+1,h+1)
    notches = unary_union([affinity.rotate(notch,90*n,origin=(0,0)) for n in range(4)])
    old_x,old_y=baseline["old_bolt_xy"]
    local_centres=[(old_x,old_y),*model.FRAME_BOLT_XYS]
    new_centres=[model._xy(math.hypot(x,y),math.degrees(math.atan2(y,x))+90*q)
                 for q in range(4) for x,y in model.FRAME_BOLT_XYS]
    for name,levels in LEVELS.items():
        print(f"Comparing sections with the previous version: {name}",flush=True)
        mesh=assembly_mesh(ROOT,name,EXPORT_FILE_NAMES.get(name,name))
        for z in levels:
            old=from_wkb(bytes.fromhex(baseline["sections"][name][str(z)]))
            new=section(mesh,z)
            if name=="base":
                nut_zone=model.M3_NUT_POCKET_AF/np.sqrt(3) if z<model.M3_NUT_POCKET_DEPTH else model.M3_BORE_DIAMETER/2
                hole_regions=unary_union([Point(x,y).buffer(float(nut_zone)+0.06,quad_segs=64)
                                         for x,y in new_centres])
                allowed=notches.union(hole_regions) if z<model.BASE_THICKNESS else Point().buffer(0)
                record(f"base_no_added_material_Z{z}",new.difference(old).area<AREA_TOLERANCE,
                       new.difference(old).area)
                if z<model.BASE_THICKNESS:
                    record(f"base_complete_corner_cutouts_Z{z}",new.intersection(notches).area<AREA_TOLERANCE,
                           new.intersection(notches).area)
                    for i,(x,y) in enumerate(new_centres):
                        probe=Point(x,y).buffer(model.M3_BORE_DIAMETER/2-0.06,quad_segs=48)
                        record(f"base_open_M3_{i+1}_Z{z}",new.intersection(probe).area<AREA_TOLERANCE,
                               new.intersection(probe).area)
            else:
                radius=model.FRAME_HEAD_BORE_DIAMETER/2 if z>=model.ASSEMBLY_TOP_Z-model.FRAME_HEAD_DEPTH else model.M3_BORE_DIAMETER/2
                allowed=unary_union([Point(x,y).buffer(radius+0.06,quad_segs=64) for x,y in local_centres])
                if z<model.BASE_THICKNESS:
                    allowed=Point().buffer(0)
                else:
                    old_probe=Point(old_x,old_y).buffer(radius-0.06,quad_segs=48)
                    record(f"corner_old_hole_filled_Z{z}",old_probe.difference(new).area<AREA_TOLERANCE,
                           old_probe.difference(new).area)
                    for i,(x,y) in enumerate(model.FRAME_BOLT_XYS):
                        probe=Point(x,y).buffer(radius-0.06,quad_segs=48)
                        record(f"corner_open_matching_M3_{i+1}_Z{z}",new.intersection(probe).area<AREA_TOLERANCE,
                               new.intersection(probe).area)
            diff=new.symmetric_difference(old)
            illegal=diff.difference(allowed)
            record(f"{name}_only_authorized_regions_Z{z}",illegal.area<AREA_TOLERANCE,
                   {"outside_allowed_mm2":illegal.area,"total_difference_mm2":diff.area})
    passed=all(c["passed"] for c in checks)
    report={"all_checks_passed":passed,"reference_zip_sha256":REFERENCE_SHA256,
            "unchanged_unique_parts":UNCHANGED,"checks":checks,"area_tolerance_mm2":AREA_TOLERANCE,
            "limits":"Byte hashes, source invariants and sampled STL material sections; no physical print test"}
    (ROOT/"reports"/"change_scope.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps({"all_checks_passed":passed,"checks":len(checks),
                      "failures":[c for c in checks if not c["passed"]]},indent=2))
    return 0 if passed else 2


if __name__=="__main__":
    raise SystemExit(main())
