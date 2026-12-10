#!/usr/bin/env python3
"""Orthographic drawing made from the exported base STL, not AI imagery."""
from pathlib import Path
import argparse
import json
import math
import numpy as np
import trimesh
from shapely.geometry import Polygon, GeometryCollection
from shapely import from_wkb
from PIL import Image,ImageDraw,ImageFont

import reference_model as ref
import base_rounded as model

ROOT=Path(__file__).resolve().parents[1]


def dejavu_font_path():
    """DejaVu Sans z Linuxu, jinak stejné písmo přibalené k matplotlib (Windows)."""
    linux=Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    if linux.exists():return str(linux)
    try:
        import matplotlib
        bundled=Path(matplotlib.get_data_path())/"fonts"/"ttf"/"DejaVuSans.ttf"
        if bundled.exists():return str(bundled)
    except ImportError:pass
    return None


def section(mesh,level):
    path=mesh.section(plane_origin=[0,0,level],plane_normal=[0,0,1])
    result=GeometryCollection()
    if path is None:return result
    for loop in path.discrete:
        if len(loop)<4 or not np.allclose(loop[0],loop[-1],atol=1e-6):
            raise ValueError("Open STL section")
        polygon=Polygon(loop[:,:2])
        if not polygon.is_valid:polygon=polygon.buffer(0)
        result=result.symmetric_difference(polygon)
    return result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--reference-base",type=Path)
    args=parser.parse_args()
    baseline_file=ROOT/"reports/base_circle_preview_baseline.json"
    if args.reference_base:
        old=trimesh.load_mesh(args.reference_base,process=True)
        baseline={"old_outline_section_wkb":section(old,3.50).wkb_hex}
        baseline_file.write_text(json.dumps(baseline),encoding="utf-8")
    else:baseline=json.loads(baseline_file.read_text())
    old=from_wkb(bytes.fromhex(baseline["old_outline_section_wkb"]))
    # v001: zaoblená základna je uložená jako base_circle.*.
    mesh=trimesh.load_mesh(ROOT/"exports/base_circle.stl",process=True)
    body=section(mesh,3.50); raised=section(mesh,4.10)
    image=Image.new("RGB",(1500,980),"white")
    draw=ImageDraw.Draw(image)
    fp=dejavu_font_path()
    if fp:title=ImageFont.truetype(fp,30); font=ImageFont.truetype(fp,21); small=ImageFont.truetype(fp,18)
    else:title=font=small=ImageFont.load_default()
    def polygons(geom):
        return [geom] if geom.geom_type=="Polygon" else [g for g in geom.geoms if g.geom_type=="Polygon"]
    def mapping(x,y,origin,scale):return origin[0]+scale*x,origin[1]-scale*y
    def dashed(points,color,width=2):
        for p,q in zip(points,points[1:]):
            length=math.dist(p,q)
            for start in np.arange(0,length,12.0):
                a=start/length; b=min(start+6.0,length)/length
                draw.line((p[0]+a*(q[0]-p[0]),p[1]+a*(q[1]-p[1]),
                           p[0]+b*(q[0]-p[0]),p[1]+b*(q[1]-p[1])),fill=color,width=width)
    def geometry(geom,origin,scale,fill=None,color="#375f78",dotted=False):
        for poly in polygons(geom):
            points=[mapping(x,y,origin,scale) for x,y in poly.exterior.coords]
            if fill:draw.polygon(points,fill=fill)
            if dotted:dashed(points,color)
            else:draw.line(points,fill=color,width=2)
            if dotted:continue
            for loop in poly.interiors:
                points=[mapping(x,y,origin,scale) for x,y in loop.coords]
                if fill:draw.polygon(points,fill="white")
                draw.line(points,fill=color,width=2)
    left=(405,460); scale=2.45
    geometry(body,left,scale,fill="#e5f1f7",color="#2481ac")
    geometry(raised,left,scale,color="#8b9ba5")
    geometry(old,left,scale,color="#c0a78b",dotted=True)
    draw.text((60,35),"v001 · zaoblená základna proti hranaté",font=title,fill="#25445b")
    draw.text((60,82),"Hranatá základna: přerušovaně. Zaoblená: modře.",font=font,fill="#687a87")
    # Detail is the actual first-quadrant STL section.
    from shapely.geometry import box
    right=(805,750); detail_scale=4.35
    geometry(body.intersection(box(0,0,125,125)),right,detail_scale,fill="#e5f1f7",color="#2481ac")
    geometry(raised.intersection(box(0,0,125,125)),right,detail_scale,color="#8b9ba5")
    for index,(x,y) in enumerate(ref.FRAME_BOLT_XYS,1):
        for origin,s in ((left,scale),(right,detail_scale)):
            px,py=mapping(x,y,origin,s); r=4*s
            draw.ellipse((px-r,py-r,px+r,py+r),outline="#078baf",width=3)
        px,py=mapping(x,y,right,detail_scale)
        label_x=px-44 if index==1 else px+22
        draw.text((label_x,py-12),str(index),font=font,fill="#078baf")
    draw.text((805,140),"Detail: otvory a piny ve stejných polohách",font=font,fill="#25445b")
    draw.text((60,815),"Rozměry stále 248 × 248 mm · tloušťka desky 4 mm",font=font,fill="#25445b")
    draw.text((60,853),"Oblouky R136,5 mm od středu; čtyři krátké přímé boky.",font=font,fill="#25445b")
    draw.text((805,815),"1: (110,70) mm   2: (70,110) mm",font=font,fill="#078baf")
    draw.text((805,853),"Okolí šroubů, matic a pinů shodné s hranatou základnou.",font=font,fill="#25445b")
    draw.text((60,911),"Zobrazeny skutečné řezy STL zaoblené základny. Celkový rozměrový box je stále čtvercový; vnější obálka má zaoblené rohy.",font=small,fill="#687a87")
    output=ROOT/"previews/base_rounded_comparison.png"
    image.save(output)
    print(output)
    return 0


if __name__=="__main__":
    raise SystemExit(main())
