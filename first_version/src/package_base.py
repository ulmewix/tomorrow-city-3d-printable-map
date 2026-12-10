#!/usr/bin/env python3
"""Package the two verified base exports plus their source and documentation."""
from pathlib import Path
import hashlib,json,zipfile

ROOT=Path(__file__).resolve().parents[1]
# Sloučená first_version/: soubory zaoblené základny (ostatní patří k celému modelu).
REPORT=ROOT/"reports/verification_report_base_circle.json"
CHECKSUMS=ROOT/"SHA256SUMS_base_circle.txt"
FILES=("README.md","exports/base_circle.step","exports/base_circle.stl",
       "previews/base_rounded_comparison.png","reports/v6_baseline.json",
       "reports/v6_preview_baseline.json","reports/verification_report_base_circle.json",
       "requirements_base_circle.txt","src/base_rounded.py","src/build_and_verify.py",
       "src/package_base.py","src/render_preview.py","src/v6_reference_model.py")
# Report vytvořený před sloučením uvádí exporty pod původními názvy.
LEGACY_EXPORT_NAMES={"base.step":"base_circle.step","base.stl":"base_circle.stl"}


def digest(path):
    with path.open("rb") as file:return hashlib.file_digest(file,"sha256").hexdigest()


def main():
    report=json.loads(REPORT.read_text())
    if not report["all_checks_passed"]:raise RuntimeError("Base verification did not pass")
    for name,expected in report["export_sha256"].items():
        name=LEGACY_EXPORT_NAMES.get(name,name)
        if digest(ROOT/"exports"/name)!=expected:raise RuntimeError("Export changed after verification: "+name)
    files=[ROOT/name for name in FILES]
    missing=[p.relative_to(ROOT).as_posix() for p in files if not p.is_file()]
    if missing:raise RuntimeError("Missing rounded base files: "+", ".join(missing))
    checksums="\n".join(f"{digest(p)}  {p.relative_to(ROOT).as_posix()}" for p in files)+"\n"
    CHECKSUMS.write_text(checksums,encoding="utf-8",newline="\n")
    files.append(CHECKSUMS)
    output=ROOT.parent/"Mesto_zitrka_prvni_verze_base_circle.zip"
    with zipfile.ZipFile(output,"w",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in files:z.write(p,arcname=f"{ROOT.name}/{p.relative_to(ROOT).as_posix()}")
    with zipfile.ZipFile(output) as z:
        assert z.testzip() is None
        for line in checksums.splitlines():
            expected,rel=line.split("  ",1)
            assert hashlib.sha256(z.read(ROOT.name+"/"+rel)).hexdigest()==expected
    print(json.dumps({"archive":str(output),"files":len(files),"bytes":output.stat().st_size,"sha256":digest(output)},indent=2))
    return 0


if __name__=="__main__":raise SystemExit(main())
