#!/usr/bin/env python3
"""Compare the tooth generator and all six profiles against the frozen reference.

First use: --reference /path/to/reference/src/city_of_tomorrow.py
Subsequent use: the bundled baseline reports/gear_baseline.json is sufficient.
Hole diameters, gear backing material, and upper plates are not tooth profiles.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import city_of_tomorrow as model

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "reports" / "gear_baseline.json"
PARAMETERS = ("MODULE", "PRESSURE_ANGLE", "BACKLASH", "GEAR_FACE_WIDTH",
              "PROFILE_SHIFT", "DEDENDUM_FACTOR", "INVOLUTE_SAMPLES",
              "TIP_ARC_SAMPLES", "ROOT_ARC_SAMPLES", "N_A", "N_AB_IDLER",
              "N_B_INNER", "N_B_OUTER", "N_BC_IDLER", "N_C")
FUNCTIONS = ("gear_dimensions", "_involute_polar_angle", "_polar", "_angle_samples",
             "external_gear_outline", "internal_gear_void_outline",
             "_face_from_outline", "_extrude_outline", "make_external_gear",
             "make_internal_void")
PROFILES = (("A36", 36, False), ("P18", 18, False), ("B72", 72, True),
            ("B88", 88, False), ("P44", 44, False), ("C176", 176, True))


def signatures(module, source: Path) -> dict:
    tree = ast.parse(source.read_text(encoding="utf-8"))
    nodes = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    functions = {name: hashlib.sha256(ast.dump(nodes[name], include_attributes=False)
                 .encode("utf-8")).hexdigest() for name in FUNCTIONS}
    profiles = {}
    for name, teeth, internal in PROFILES:
        fn = module.internal_gear_void_outline if internal else module.external_gear_outline
        points = fn(teeth)
        profiles[name] = {"vertices": len(points), "sha256": hashlib.sha256(
            json.dumps(points, separators=(",", ":")).encode("utf-8")).hexdigest()}
    return {"parameters": {name: getattr(module, name) for name in PARAMETERS},
            "function_ast_sha256": functions, "profile_sha256": profiles}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reference", type=Path)
    args = parser.parse_args()
    if args.reference:
        spec = importlib.util.spec_from_file_location("city_gear_reference", args.reference)
        reference = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = reference
        spec.loader.exec_module(reference)
        baseline = signatures(reference, args.reference)
        BASELINE.write_text(json.dumps(baseline, indent=2), encoding="utf-8")
    else:
        baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
    current = signatures(model, Path(model.__file__))
    passed = current == baseline
    report = {"all_checks_passed": passed,
              "scope": "All protected parameters, ten generator functions (AST), and six exact sampled involute outlines",
              "reference": "Frozen reference recovered from an earlier working version; ZIP SHA256 bd756fd0c59cc989f9dd19e4e586e83b09f9b6b1cb51acf3df0a67067c82719e",
              "reference_baseline": baseline, "current": current}
    (ROOT / "reports" / "gear_preservation.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8")
    print(f"Protected gear comparison: {'PASS' if passed else 'FAIL'}", flush=True)
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
