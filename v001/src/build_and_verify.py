#!/usr/bin/env python3
"""Generate and verify ONLY the rounded base; exact CAD differences protect the square base interfaces.

First run: --reference-dir /path/to/v001
The bundled baseline records the original generator source and individual export
hashes. A later run does not require the other print parts.
Printer-fit examples use explicitly stated 18x28 mm corner exclusion zones;
they are not a claim of validation in the user's unidentified printer profile.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import math
import cadquery as cq
import trimesh
from shapely.geometry import MultiPoint, Polygon, box
from shapely import affinity

import base_rounded as model
import reference_model as ref

ROOT=Path(__file__).resolve().parents[1]
BASELINE=ROOT/"reports/base_circle_baseline.json"
# v001: zaoblená základna je uložená jako base_circle.*,
# hranatá základna jako base_square.*.
BASE_STEP="base_circle.step"
BASE_STL="base_circle.stl"
REFERENCE_BASE_STEP="base_square.step"
REPORT=ROOT/"reports/verification_report_base_circle.json"
VOLUME_TOLERANCE=1e-5


def digest(path):
    with Path(path).open("rb") as file:
        return hashlib.file_digest(file,"sha256").hexdigest()


def reference_source(reference_dir):
    """Zmrazená kopie původního generátoru (v001: reference_model.py), u starších balíčků city_of_tomorrow.py."""
    frozen=reference_dir/"src/reference_model.py"
    return frozen if frozen.exists() else reference_dir/"src/city_of_tomorrow.py"


def difference_volume(a,b):
    return a.cut(b).val().Volume()+b.cut(a).val().Volume()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--reference-dir",type=Path)
    args=parser.parse_args()
    if args.reference_dir:
        baseline={"reference_zip_sha256":"af86dedec35abc3b3d8bc4af49994f7d83d66bee839d3a7f8f677ddcdefb122d",
                  "source_sha256":digest(reference_source(args.reference_dir)),
                  "base_step_sha256":digest(args.reference_dir/"exports"/REFERENCE_BASE_STEP),
                  "unchanged_export_sha256":{p.name:digest(p) for p in sorted((args.reference_dir/"exports").glob("*"))
                                             if p.stem not in {"base","base_square","base_circle","complete_assembly","complete_assembly_reference"}}}
        BASELINE.write_text(json.dumps(baseline,indent=2),encoding="utf-8")
    else:
        baseline=json.loads(BASELINE.read_text())
    print("Building square base and rounded perimeter",flush=True)
    original,updated=model.make_base()
    checks=[]
    def record(name,passed,value):
        checks.append({"name":name,"passed":bool(passed),"value":value})
    record("original_generator_byte_identical",digest(Path(ref.__file__))==baseline["source_sha256"],digest(Path(ref.__file__)))
    record("updated_base_valid_single_solid",updated.val().isValid() and len(updated.val().Solids())==1,
           {"valid":updated.val().isValid(),"solids":len(updated.val().Solids())})
    removed=original.cut(updated); added=updated.cut(original)
    # Every possible authorized change is outside R124, within the 4mm plate.
    allowed=ref._annulus(ref.BASE_SIDE/2.0,2*ref.BASE_SIDE,ref.BASE_THICKNESS)
    illegal_removed=removed.cut(allowed).val().Volume()
    illegal_added=added.cut(allowed).val().Volume()
    record("only_outer_plate_material_changes",max(illegal_removed,illegal_added)<VOLUME_TOLERANCE,
           {"removed_mm3":removed.val().Volume(),"added_mm3":added.val().Volume(),
            "illegal_removed_mm3":illegal_removed,"illegal_added_mm3":illegal_added})
    inner=ref._disk(ref.BASE_SIDE/2.0,20.0,-0.1)
    protected_diff=difference_volume(original.intersect(inner),updated.intersect(inner))
    record("all_inner_mechanism_geometry_identical",protected_diff<VOLUME_TOLERANCE,protected_diff)
    above=cq.Workplane("XY").rect(500,500).extrude(20).translate((0,0,ref.BASE_THICKNESS))
    above_diff=difference_volume(original.intersect(above),updated.intersect(above))
    record("all_raised_axles_guides_and_pins_identical",above_diff<VOLUME_TOLERANCE,above_diff)
    interface_reference=original
    if args.reference_dir:
        interface_reference=cq.importers.importStep(str(args.reference_dir/"exports"/REFERENCE_BASE_STEP))
    print("Checking 12 locating pins and eight M3 mount neighbourhoods",flush=True)
    for quadrant in range(4):
        for index,angle in enumerate(ref.FRAME_PIN_ANGLES,1):
            x,y=ref._xy(ref.FRAME_PIN_RADIUS,angle+90*quadrant)
            probe=ref._disk(3.6,11).translate((x,y,0))
            delta=difference_volume(interface_reference.intersect(probe),updated.intersect(probe))
            record(f"pin_{quadrant+1}_{index}_and_surrounding_material_unchanged",delta<VOLUME_TOLERANCE,delta)
        for index,(x,y) in enumerate(ref.FRAME_BOLT_XYS,1):
            x,y=ref._xy(math.hypot(x,y),math.degrees(math.atan2(y,x))+90*quadrant)
            # Full nut/bore envelope plus at least the prescribed 2.4mm wall.
            probe=ref._disk(ref.M3_NUT_POCKET_AF/math.sqrt(3.0)+model.MINIMUM_NUT_SIDE_WALL,11).translate((x,y,0))
            delta=difference_volume(interface_reference.intersect(probe),updated.intersect(probe))
            record(f"M3_{quadrant+1}_{index}_hole_nut_pocket_and_surround_unchanged",delta<VOLUME_TOLERANCE,delta)
    if args.reference_dir:
        print("Checking square base STEP compatibility in interface neighbourhoods",flush=True)
        actual=interface_reference
        delta=difference_volume(actual.intersect(inner),updated.intersect(inner))
        record("square_base_STEP_inner_interfaces_identical",delta<VOLUME_TOLERANCE,delta)
        delta=difference_volume(actual.intersect(above),updated.intersect(above))
        record("square_base_STEP_all_raised_geometry_identical",delta<VOLUME_TOLERANCE,delta)
        record("square_base_file_untouched",digest(args.reference_dir/"exports"/REFERENCE_BASE_STEP)==baseline["base_step_sha256"],baseline["base_step_sha256"])
        for name,expected in baseline["unchanged_export_sha256"].items():
            record("unchanged_original_export_"+name,digest(args.reference_dir/"exports"/name)==expected,expected)
    print(f"Exporting only {BASE_STEP} and {BASE_STL}",flush=True)
    cq.exporters.export(updated,str(ROOT/"exports"/BASE_STEP))
    cq.exporters.export(updated,str(ROOT/"exports"/BASE_STL),tolerance=ref.STL_LINEAR_TOLERANCE,
                        angularTolerance=ref.STL_ANGULAR_TOLERANCE)
    imported=cq.importers.importStep(str(ROOT/"exports"/BASE_STEP))
    bbox=imported.val().BoundingBox()
    record("STEP_reimport_valid_single_solid",imported.val().isValid() and len(imported.val().Solids())==1,
           {"valid":imported.val().isValid(),"solids":len(imported.val().Solids())})
    # Use exact design limits rather than a cached OCC triangulation box.
    # Exporting shared faces can expand cached bounds by the mesh deflection.
    record("original_bounding_box_and_height_retained",all(abs(a-b)<1e-5 for a,b in
           zip((bbox.xlen,bbox.ylen,bbox.zlen,bbox.zmin),
               (ref.BASE_SIDE,ref.BASE_SIDE,ref.BASE_THICKNESS+ref.AXLE_HEIGHT,0.0))),
           {"x_mm":bbox.xlen,"y_mm":bbox.ylen,"height_mm":bbox.zlen,"bottom_z_mm":bbox.zmin})
    mesh=trimesh.load_mesh(ROOT/"exports"/BASE_STL,process=True)
    record("STL_watertight_single_body",mesh.is_watertight and mesh.is_winding_consistent and mesh.body_count==1
           and len(mesh.split(only_watertight=False))==1,
           {"watertight":mesh.is_watertight,"winding_consistent":mesh.is_winding_consistent,
            "body_count":mesh.body_count,"faces":len(mesh.faces)})
    new_hull=MultiPoint(mesh.vertices[:,:2]).convex_hull
    # Reference hull from the square base outline; raised features project within it.
    old_poly=Polygon(ref._base_outline())
    h=ref.BASE_SIDE/2; w=ref.BASE_CORNER_NOTCH
    notch=box(h-w,h-w,h+1,h+1)
    for q in range(4):old_poly=old_poly.difference(affinity.rotate(notch,90*q,origin=(0,0)))
    old_hull=old_poly.convex_hull
    analytic=Polygon(model.outline_points(320))
    record("outer_convex_hull_matches_rounded_outline",new_hull.hausdorff_distance(analytic)<0.04,
           {"hausdorff_mm":new_hull.hausdorff_distance(analytic),"old_hull_area_mm2":old_hull.area,
            "new_hull_area_mm2":new_hull.area})
    printer_examples=[]
    # Examples only: the user's exact printer/profile is currently unknown.
    for side in (250.0,256.0):
        placement=(side/2,side/2)
        placed_new=affinity.translate(new_hull,*placement)
        placed_old=affinity.translate(old_hull,*placement)
        for width,height in ((18,28),(28,28)):
            forbidden=box(0,0,width,height)
            printer_examples.append({"bed_side_mm":side,"center_xy_mm":placement,
                "assumed_corner_exclusion_mm":[width,height],"old_hull_overlap_mm2":placed_old.intersection(forbidden).area,
                "new_hull_overlap_mm2":placed_new.intersection(forbidden).area,
                "new_clearance_to_zone_mm":placed_new.distance(forbidden),
                "actual_printer_profile_verified":False})
    outline_wall=min(model.OUTLINE_RADIUS-math.hypot(x,y)
                    -ref.M3_NUT_POCKET_AF/math.sqrt(3.0) for x,y in ref.FRAME_BOLT_XYS)
    record("minimum_radial_nut_pocket_wall",outline_wall>=model.MINIMUM_NUT_SIDE_WALL,outline_wall)
    report={"all_checks_passed":all(c["passed"] for c in checks),"checks":checks,
            "outline_radius_from_center_mm":model.OUTLINE_RADIUS,"reference_zip_sha256":baseline["reference_zip_sha256"],
            "bbox_mm":[bbox.xlen,bbox.ylen,bbox.zlen],"printer_fit_examples":printer_examples,
            "changed_printable_parts":["base"],"other_parts_exported":False,
            "mount_interface_reference":"Exported square base STEP" if args.reference_dir else "Frozen reference generator",
            "export_sha256":{name:digest(ROOT/"exports"/name) for name in (BASE_STEP,BASE_STL)},
            "limits":"Exact nominal CAD comparison plus STL checks. No physical print, no user printer profile or Bambu Studio session validation."}
    REPORT.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(json.dumps({"all_checks_passed":report["all_checks_passed"],"checks":len(checks),
                      "failures":[c for c in checks if not c["passed"]],"printer_examples":printer_examples},indent=2),flush=True)
    return 0 if report["all_checks_passed"] else 2


if __name__=="__main__":
    raise SystemExit(main())
