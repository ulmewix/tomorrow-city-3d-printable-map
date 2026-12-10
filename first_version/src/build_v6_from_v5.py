#!/usr/bin/env python3
"""Rebuild only base and corner_cover, preserving all other V5 exports.

Run on the supplied V6 project. The six unchanged unique parts are imported
for assembly export but their individual STEP and STL files are not rewritten.
"""
from pathlib import Path
import cadquery as cq
import city_of_tomorrow as model

ROOT = Path(__file__).resolve().parents[1]
CHANGED = {"base":model.make_base, "corner_cover":model.make_corner_cover}


def main() -> int:
    parts = {}
    for name in ("base","ring_A","ring_B","ring_C","idler_small","idler_large",
                 "center_retainer","corner_cover"):
        if name in CHANGED:
            print(f"Building edited part {name}",flush=True)
            parts[name] = CHANGED[name]()
        else:
            print(f"Loading unchanged V5 part {name}",flush=True)
            parts[name] = cq.importers.importStep(str(ROOT/"exports"/f"{name}.step"))
    created = model.export_models(parts, ROOT, only_names=CHANGED)
    # Sloučená first_version/: hranatá základna se ukládá jako base_square.*,
    # vedle zaoblené base_circle.*.
    for ext in ("step", "stl"):
        target = ROOT/"exports"/f"base_square.{ext}"
        (ROOT/"exports"/f"base.{ext}").replace(target)
        created[f"base.{ext}"] = target
    report = model.verify_model(parts,created,ROOT)
    model.write_markdown_report(report,ROOT)
    print(f"All main checks passed: {report['all_checks_passed']}",flush=True)
    return 0 if report["all_checks_passed"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
