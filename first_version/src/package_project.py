#!/usr/bin/env python3
"""Package only a passing first version; generate checksums and verify ZIP CRC."""
from pathlib import Path
import hashlib
import json
import zipfile
import city_of_tomorrow as model

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    for name in ("verification_report.json", "gear_preservation.json", "assembly_sections.json", "v5_v6_scope.json"):
        report = json.loads((ROOT / "reports" / name).read_text(encoding="utf-8"))
        if not report["all_checks_passed"]:
            raise RuntimeError(f"Refusing to package failing project: {name}")
    main_report = json.loads((ROOT/"reports"/"verification_report.json").read_text(encoding="utf-8"))
    model.write_markdown_report(main_report,ROOT)
    files = sorted(p for p in ROOT.rglob("*") if p.is_file()
                   and "__pycache__" not in p.parts and p.name not in {"SHA256SUMS.txt","SHA256SUMS_base_circle.txt","refresh_exports.py"})
    sums = []
    for path in files:
        digest = hashlib.file_digest(path.open("rb"),"sha256").hexdigest()
        sums.append(f"{digest}  {path.relative_to(ROOT).as_posix()}")
    checksum_path = ROOT / "SHA256SUMS.txt"
    checksum_path.write_text("\n".join(sums)+"\n", encoding="utf-8", newline="\n")
    files.append(checksum_path)
    archive = ROOT.parent / "Mesto_zitrka_prvni_verze.zip"
    with zipfile.ZipFile(archive,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as output:
        for path in files:
            output.write(path,arcname=f"{ROOT.name}/{path.relative_to(ROOT).as_posix()}")
    with zipfile.ZipFile(archive) as output:
        bad = output.testzip()
        if bad:
            raise RuntimeError(f"ZIP CRC failed: {bad}")
    print(json.dumps({"archive":str(archive),"files":len(files),"bytes":archive.stat().st_size,
                      "sha256":hashlib.file_digest(archive.open("rb"),"sha256").hexdigest()},indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
