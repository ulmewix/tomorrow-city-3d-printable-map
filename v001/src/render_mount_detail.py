#!/usr/bin/env python3
"""Dimensioned mounting drawing of the square base from actual horizontal STL sections."""
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import trimesh
from shapely import affinity

import city_of_tomorrow as model
from verify_assembly_sections import section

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


def main():
    bitmap=Image.new("RGB",(1600,890),"white")
    draw=ImageDraw.Draw(bitmap)
    font_path=dejavu_font_path()
    if font_path:
        title=ImageFont.truetype(font_path,28)
        font=ImageFont.truetype(font_path,21)
        small=ImageFont.truetype(font_path,18)
    else:
        title=font=small=ImageFont.load_default()
    scale=2.40
    def xy(x,y,origin):
        return (origin[0]+scale*x,origin[1]-scale*y)
    def circle(x,y,r,origin,color,width=2):
        px,py=xy(x,y,origin)
        draw.ellipse((px-r*scale,py-r*scale,px+r*scale,py+r*scale),outline=color,width=width)
    def geometry(geom,origin,fill,outline):
        polys=[geom] if geom.geom_type=="Polygon" else list(geom.geoms)
        for poly in polys:
            if poly.geom_type!="Polygon": continue
            points=[xy(x,y,origin) for x,y in poly.exterior.coords]
            if fill is not None:
                draw.polygon(points,fill=fill)
            draw.line(points,fill=outline,width=2)
            for loop in poly.interiors:
                points=[xy(x,y,origin) for x,y in loop.coords]
                if fill is not None:
                    draw.polygon(points,fill="white")
                draw.line(points,fill=outline,width=2)
    # v001: hranatá základna je uložená jako base_square.*.
    base=trimesh.load_mesh(ROOT/"exports/base_square.stl",process=True)
    cover=trimesh.load_mesh(ROOT/"exports/corner_cover.stl",process=True)
    cover.apply_transform(np.array([[1,0,0,0],[0,-1,0,0],[0,0,-1,model.ASSEMBLY_TOP_Z],
                                     [0,0,0,1]],dtype=float))
    base_origin=(385,425); cover_origin=(905,680)
    draw.text((70,30),"v001 · hranatá základna: výkusy a otvory M3",fill="#263b4b",font=title)
    draw.text((915,30),"v001 · rohový kryt: odpovídající otvory",fill="#263b4b",font=title)
    geometry(section(base,3.50),base_origin,"#edf0f3","#647684")
    # Preserve the actual raised rails/pins projected from the 4.1 mm slice.
    raised=section(base,4.10)
    geometry(raised,base_origin,None,"#97a7b0")
    geometry(section(cover,4.10),cover_origin,"#edf0f3","#647684")
    h=model.BASE_SIDE/2; w=model.BASE_CORNER_NOTCH
    for q in range(4):
        angle=math.radians(q*90)
        def rotate(x,y):
            return (x*math.cos(angle)-y*math.sin(angle),x*math.sin(angle)+y*math.cos(angle))
        notch=[rotate(x,y) for x,y in ((h-w,h),(h-w,h-w),(h,h-w))]
        draw.line([xy(x,y,base_origin) for x,y in notch],fill="#d9443d",width=5)
        for x,y in model.FRAME_BOLT_XYS:
            rx,ry=rotate(x,y)
            circle(rx,ry,4.2,base_origin,"#0788ad",3)
    for i,(x,y) in enumerate(model.FRAME_BOLT_XYS,1):
        circle(x,y,4.2,cover_origin,"#0788ad",3)
        px,py=xy(x,y,cover_origin)
        draw.text((px+14,py-12),str(i),fill="#0788ad",font=font)
    draw.text((70,755),"4× výkus 28 × 28 mm · základna stále 248 × 248 mm",fill="#d9443d",font=font)
    draw.text((70,790),"Výkusy: x/y 96–124 mm v první čtvrtině; ostatní otočené po 90°.",fill="#263b4b",font=small)
    draw.text((915,755),"1: (110, 70) mm    2: (70, 110) mm",fill="#0788ad",font=font)
    draw.text((915,790),"Od středu základny · 2 šrouby na kryt, celkem 8.",fill="#263b4b",font=small)
    draw.text((70,835),"Zobrazeny skutečné řezy STL. Kryt je pohled v souřadnicích sestavy; otvor pro hlavu je z horní strany.",fill="#647684",font=small)
    output=ROOT/"previews/mount_detail.png"
    bitmap.save(output)
    print(output)
    return 0


if __name__=="__main__":
    raise SystemExit(main())
