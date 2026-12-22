#!/usr/bin/env python3
"""Independent check of the exported relief.

    python verify_relief.py FOOTPRINTS.csv [--exports ../exports] [--report FILE]

Works only with finished files: the STL of the relief, the table of footprints
and the exported parts of v002.  Nothing is imported from build_relief.py and
the calculation runs the other way round.  The generator bends an outline and
extrudes it; here every point of a 0.1 mm raster is assigned to its sector and
building, the prescribed height is worked out from the description and compared
with the surface of the STL seen from above.

Writes the report and returns a non-zero exit code if any check fails.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import sys
from pathlib import Path

import numpy as np
from manifold3d import Error, Manifold, Mesh

REPO = Path(__file__).resolve().parents[2]

# ----------------------------------------------------------------------------
# What the parts must look like
# ----------------------------------------------------------------------------
SCALE = 0.02  # model millimetres per real metre
STREET = 2.02  # street level above the bottom of the plate, mm
SECTORS = np.array([4, 8, 16, 16, 32, 32, 32, 32, 64, 64, 64, 64])  # belts A-L, each 500 m wide
STAGE_MIN = 39.0  # m, narrower steps of a tower are merged with the one below

EDGES = dict(A=(0.0, 39.5), B=(40.5, 79.5), C=(80.5, 120.0))  # mm
MAGNETS = dict(A=(4, 19.875), B=(8, 60.0), C=(12, 100.125))  # count and radius of the pockets in the rings
WASHER = (3.5, 0.55)  # largest radius and thickness of a washer M3, mm
GROOVE = (4.5, 0.60)  # half width and free depth of the groove, mm
WEDGE = tuple(np.radians((258.75, 292.5)))  # map angles of the test wedge

# Assembly heights of the gearbox: rings are printed face down.
RING_TOP = 12.9
OSA_PIN = 3.6  # the pin of the central tower reaches this deep below the plate

STEP = 0.1  # raster, mm
EDGE_TOLERANCE = 0.02  # mm sideways, the chord error allowed by the description
HEIGHT_TOLERANCE = 0.01  # mm


# ----------------------------------------------------------------------------
# Meshes
# ----------------------------------------------------------------------------
def read_stl(path: Path) -> np.ndarray:
    data = path.read_bytes()
    count = int(np.frombuffer(data, "<u4", 1, 80)[0])
    if len(data) != 84 + 50 * count:
        raise ValueError(f"{path.name}: not a binary STL")
    record = np.dtype([("normal", "<f4", 3), ("corners", "<f4", (3, 3)), ("attribute", "<u2")])
    return np.frombuffer(data, record, count, 84)["corners"].copy()


def solid(triangles: np.ndarray) -> Manifold:
    """Joins equal corners; fails unless the surface is closed."""
    vertices, index = np.unique(triangles.reshape(-1, 3), axis=0, return_inverse=True)
    return Manifold(Mesh(vertices.astype(np.float32), index.reshape(-1, 3).astype(np.uint32)))


def face_up(triangles: np.ndarray) -> np.ndarray:
    """A ring or a cover from its print orientation to its place in the gearbox."""
    turned = triangles * np.array([1.0, -1.0, -1.0], np.float32)
    return turned + np.array([0.0, 0.0, RING_TOP], np.float32)


def raster(outer: float) -> tuple[np.ndarray, np.ndarray]:
    """Points of the raster; the odd offset keeps them off the axes of the map."""
    line = (np.arange(-round(outer / STEP) - 1, round(outer / STEP) + 1) + 0.37) * STEP
    return np.meshgrid(line, line)


def view_from_above(triangles: np.ndarray, x: np.ndarray) -> np.ndarray:
    """Height of the top surface in every point of the raster, NaN outside."""
    first, count = x[0, 0], x.shape[0]
    height = np.full(x.shape, -np.inf)
    a, b, c = (triangles[:, i].astype(float) for i in range(3))
    area = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    corners = triangles[:, :, :2].astype(float)
    low = np.maximum(np.ceil((corners.min(1) - first) / STEP - 1e-6), 0).astype(int)
    high = np.minimum(np.floor((corners.max(1) - first) / STEP + 1e-6), count - 1).astype(int)
    for t in np.nonzero((area > 1e-9) & (low <= high).all(1))[0]:
        (i0, j0), (i1, j1) = low[t], high[t]
        px = first + STEP * np.arange(i0, i1 + 1)
        py = first + STEP * np.arange(j0, j1 + 1)[:, None]
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = a[t], b[t], c[t]
        wb = ((px - ax) * (cy - ay) - (py - ay) * (cx - ax)) / area[t]
        wc = ((bx - ax) * (py - ay) - (by - ay) * (px - ax)) / area[t]
        inside = (wb >= -1e-6) & (wc >= -1e-6) & (wb + wc <= 1.0 + 1e-6)
        window = height[j0:j1 + 1, i0:i1 + 1]
        np.maximum(window, np.where(inside, az + wb * (bz - az) + wc * (cz - az), -np.inf), out=window)
    height[np.isinf(height)] = np.nan
    return height


def view_from_below(triangles: np.ndarray, x: np.ndarray) -> np.ndarray:
    """Height of the bottom surface in every point of the raster."""
    return -view_from_above(triangles[:, ::-1] * np.array([1.0, 1.0, -1.0], np.float32), x)


# ----------------------------------------------------------------------------
# Heights prescribed by the description, in real metres
# ----------------------------------------------------------------------------
def arc(sectors: int, r):
    """Usable length of the arc in a sector: without half a street on each side."""
    return r * (2.0 * np.pi / sectors - 2.0 * np.arcsin(25.0 / r))


class Building:
    """One row of the table; rows are given in real metres."""

    def __init__(self, row: dict[str, str]) -> None:
        self.belt = "ABCDEFGHIJKL".index(row["sektor"][0])
        self.sector = int(row["sektor"][1:]) - 1
        self.name = f"{row['sektor']}.{row['id']}"
        self.shape, self.top = row["tvar"], float(row["vyska_m"])
        self.r0, self.r1 = float(row["r_min_m"]), float(row["r_max_m"])
        self.u0, self.u1 = float(row["u_min"]), float(row["u_max"])
        self.x, self.y = float(row["x_m"]), float(row["y_m"])
        self.depth, self.middle = self.r1 - self.r0, (self.r0 + self.r1) / 2.0
        self.arc = float(arc(SECTORS[self.belt], self.middle))
        self.width = (self.u1 - self.u0) * self.arc

    def inside(self, wedge: tuple[float, float]) -> bool:
        """True if the whole building lies between two map angles."""
        step = 2.0 * np.pi / SECTORS[self.belt]
        for r in (self.r0, self.r1):
            street = np.arcsin(25.0 / r)
            for u in (self.u0, self.u1):
                if not wedge[0] <= self.sector * step + street + u * (step - 2.0 * street) <= wedge[1]:
                    return False
        return True

    def narrow_end(self, depth: float, width: float) -> float:
        """Smallest dimension of a centred step."""
        inner = self.middle - depth * self.depth / 2.0
        return min(depth * self.depth, width * (self.u1 - self.u0) * float(arc(SECTORS[self.belt], inner)))

    def steps(self) -> list[tuple[float, float, float]]:
        """Centred steps above the full plan: share of depth, share of width, top."""
        if self.shape == "věž":
            crown = 0.26 if self.name in ("A2.1", "A4.1") else 0.46
            if self.narrow_end(0.72, 0.66) < STAGE_MIN:
                return [(1.0, 1.0, self.top)]
            if self.narrow_end(0.50, crown) < STAGE_MIN:
                return [(1.0, 1.0, 0.25 * self.top), (0.72, 0.66, self.top)]
            return [(1.0, 1.0, 0.25 * self.top), (0.72, 0.66, 0.78 * self.top), (0.50, crown, self.top)]
        return {
            "plochá": [(1.0, 1.0, self.top)],
            "dvojvěží": [(1.0, 1.0, 0.35 * self.top)],
            "terasy": [(1.0, 1.0, 0.5 * self.top), (0.76, 0.76, 0.75 * self.top), (0.52, 0.52, self.top)],
            "ústřední hala": [(1.0, 1.0, 0.6 * self.top), (0.60, 0.72, self.top)],
            "kupole": [(1.0, 1.0, 0.6 * self.top)],
            "zámek": [(1.0, 1.0, 40.0), (0.70, 0.55, 160.0)],
        }.get(self.shape, [])

    def height(self, r, u, x, y):
        """Height of this building in points given in both coordinate systems."""
        d, w = (r - self.r0) / self.depth, (u - self.u0) / (self.u1 - self.u0)
        inside = (d >= 0.0) & (d <= 1.0) & (w >= 0.0) & (w <= 1.0)
        z = np.zeros_like(r)

        def lift(where, top) -> None:
            np.maximum(z, np.where(where, top, 0.0), out=z)

        for depth, width, top in self.steps():
            lift((np.abs(d - 0.5) <= depth / 2.0) & (np.abs(w - 0.5) <= width / 2.0), top)
        if self.shape == "dvojvěží":
            lift((d >= 0.18) & (d <= 0.82) & (((w >= 0.06) & (w <= 0.36)) | ((w >= 0.64) & (w <= 0.94))), self.top)
        elif self.shape == "schody":
            lift(inside, 30.0 * np.clip(np.ceil((r - self.r0) / 90.0), 1, 5))
        elif self.shape == "klenba":
            across = 2.0 * (d if self.width >= self.depth else w) - 1.0
            lift(inside, self.top * (0.7 + 0.3 * np.sqrt(np.clip(1.0 - across ** 2, 0.0, 1.0))))
        elif self.shape == "kupole":
            q = ((d - 0.5) / 0.38) ** 2 + ((w - 0.5) / 0.38) ** 2
            lift(q <= 1.0, self.top * (0.6 + 0.4 * np.sqrt(np.clip(1.0 - q, 0.0, 1.0))))
        elif self.shape == "zámek":
            lift((np.abs(r - self.middle) <= 25.0) & (np.abs(w - 0.5) * self.width <= 40.0), 180.0)
        elif self.shape == "kruh":
            lift(np.hypot(x - self.x, y - self.y) <= 50.0, self.top)
        elif self.shape.startswith("ovál"):
            self.stadium(r - self.middle, (w - 0.5) * self.width, lift)
        elif self.shape == "nádraží":
            lift(inside, 48.0)
            across = np.clip((r - 1595.0) / 70.0, -1.0, 1.0)
            lift(inside & (r <= 1665.0), 64.0 + 32.0 * np.sqrt(1.0 - across ** 2))
            lift(inside & (r >= 1665.0) & ((w <= 0.2) | (w >= 0.8)), 80.0)
            lift(inside & (r >= 1665.0) & (r <= 1865.0) & (w >= 0.27) & (w <= 0.73), 160.0)
            lift(inside & (r >= 1715.0) & (r <= 1815.0) & (w >= 0.34) & (w <= 0.66), 240.0)
        return z

    def stadium(self, p, q, lift) -> None:
        """Stands between two ellipses; the inner axes are 100 m shorter."""
        a, b = self.depth / 2.0 - 50.0, self.width / 2.0 - 50.0
        t = np.zeros_like(p)  # 0 on the inner ellipse, 1 on the outer one
        for bit in range(1, 31):
            grown = t + 0.5 ** bit
            t = np.where((p / (a + 50.0 * grown)) ** 2 + (q / (b + 50.0 * grown)) ** 2 >= 1.0, grown, t)
        stands = ((p / a) ** 2 + (q / b) ** 2 >= 1.0) & ((p / (a + 50.0)) ** 2 + (q / (b + 50.0)) ** 2 <= 1.0)
        # baseball: 40 m behind the home plate at the inner arc, 20 m at the outer one
        rim = 30.0 - 10.0 * p / (a + 50.0 * t) if "baseball" in self.shape else self.top
        lift(stands, 10.0 + (rim - 10.0) * t)


def prescribed(buildings: dict[tuple[int, int], list[Building]], x_mm, y_mm, hits=None) -> np.ndarray:
    """Height above the street in points given in model millimetres."""
    x, y = x_mm / SCALE, y_mm / SCALE
    r, angle = np.hypot(x, y), np.arctan2(x, y) % (2.0 * np.pi)
    belt = np.clip((r // 500.0).astype(int), 0, 11)
    step = 2.0 * np.pi / SECTORS[belt]
    sector = np.minimum((angle // step).astype(int), SECTORS[belt] - 1)
    street = np.arcsin(np.minimum(25.0 / r, 1.0))
    u = (angle - sector * step - street) / (step - 2.0 * street)

    z = np.where((r >= 5960.0) & (r <= 6000.0), 40.0, 0.0)  # the rim of the city
    axis = np.round(angle / np.radians(5.625))  # the nearest of 64 bridges
    aside = np.abs(r * np.sin(angle - axis * np.radians(5.625)))
    z[(r >= 3875.0) & (r <= 3975.0) & (aside > np.where(axis % 2 == 0, 25.0, 20.0))] = -10.0

    key = belt * 64 + sector
    order = np.argsort(key, kind="stable")
    ends = np.searchsorted(key[order], np.arange(12 * 64 + 1))
    for (b, s), group in buildings.items():
        here = order[ends[b * 64 + s]:ends[b * 64 + s + 1]]
        for building in group:
            top = building.height(r[here], u[here], x[here], y[here])
            z[here] = np.where(top > 0.0, np.maximum(z[here], top), z[here])
            if hits is not None:
                hits[building.name] = int((top > 0.0).sum())
    return z


# ----------------------------------------------------------------------------
# Report
# ----------------------------------------------------------------------------
class Report:
    def __init__(self) -> None:
        self.lines: list[str] = []
        self.count = self.failed = 0

    def section(self, title: str) -> None:
        self.lines += ["", f"## {title}", "", "| Kontrola | Stav | Naměřeno |", "|---|:---:|---|"]
        print(f"\n{title}")

    def check(self, name: str, passed: bool, measured: str) -> None:
        self.count += 1
        self.failed += not passed
        state = "PASS" if passed else "**FAIL**"
        self.lines.append(f"| {name} | {state} | {measured} |")
        print(f"  {'ok  ' if passed else 'FAIL'} {name}: {measured}", flush=True)


def number(value: float, digits: int = 2) -> str:
    return f"{value:.{digits}f}".replace(".", ",")


def checksums(listing: Path, folder: Path) -> tuple[int, list[str]]:
    rows = [line.split(None, 1) for line in listing.read_text(encoding="utf-8").splitlines() if line.strip()]
    wrong = [name for digest, name in rows
             if hashlib.sha256((folder / name.lstrip("* ")).read_bytes()).hexdigest() != digest]
    return len(rows), wrong


# ----------------------------------------------------------------------------
# Checks
# ----------------------------------------------------------------------------
def check_surface(report: Report, name: str, ring: str, triangles: np.ndarray, buildings, wedge=None) -> np.ndarray:
    """Compares a part of the relief with the table; returns its top view."""
    inner, outer = max(EDGES[ring][0], 3.7), EDGES[ring][1]  # relief A has a hole for the central tower
    x, y = raster(outer)
    radius, angle = np.hypot(x, y), np.arctan2(x, y) % (2.0 * np.pi)
    top, bottom = view_from_above(triangles, x), view_from_below(triangles, x)
    inside = np.ones(x.shape, bool)
    if wedge:
        margin = EDGE_TOLERANCE / np.maximum(radius, 1.0)
        inside = (angle > wedge[0] + margin) & (angle < wedge[1] - margin)
        outside = (angle < wedge[0] - margin) | (angle > wedge[1] + margin)
        report.check(f"{name}: nic mimo výřez", np.isnan(top[outside]).all(),
                     f"{number(np.degrees(wedge[1] - wedge[0]))}° z kruhu")
    covered = inside & (radius > inner + EDGE_TOLERANCE) & (radius < outer - EDGE_TOLERANCE)
    px, py, measured = x[covered], y[covered], top[covered] - STREET

    mine = {key: [b for b in group if not wedge or b.inside(wedge)] for key, group in buildings.items()
            if "ABCDEFGHIJKL"[key[0]] in dict(A="ABCD", B="EFGH", C="IJKL")[ring]}
    hits: dict[str, int] = {}
    centre = prescribed(mine, px, py, hits) * SCALE
    low, high = centre.copy(), centre.copy()
    for k in range(8):
        shift = EDGE_TOLERANCE * np.array([np.cos(k * np.pi / 4.0), np.sin(k * np.pi / 4.0)])
        near = prescribed(mine, px + shift[0], py + shift[1]) * SCALE
        np.minimum(low, near, out=low)
        np.maximum(high, near, out=high)
    error = np.maximum(np.maximum(low - measured, measured - high), 0.0)
    wrong = int((~(error <= HEIGHT_TOLERANCE)).sum())
    report.check(f"{name}: výška povrchu proti popisu a tabulce", wrong == 0,
                 f"{px.size} bodů, neodpovídá {wrong}, největší odchylka {number(np.nanmax(error), 4)} mm")
    fewest = min(hits, key=hits.get)
    report.check(f"{name}: každá stavba je změřená", hits[fewest] >= 30,
                 f"{len(hits)} staveb, nejméně bodů {hits[fewest]} ({fewest})")

    volume, whole = float(np.nansum(top - bottom)) * STEP ** 2, solid(triangles).volume()
    report.check(f"{name}: uvnitř není dutina", abs(volume / whole - 1.0) < 0.002,
                 f"objem z pohledů {number(volume / 1000.0, 3)} cm³, objem sítě {number(whole / 1000.0, 3)} cm³")
    middle = MAGNETS[ring][1]
    groove = inside & (np.abs(radius - middle) < GROOVE[0] - EDGE_TOLERANCE)
    report.check(f"{name}: drážka je volná po celé délce", bottom[groove].min() >= GROOVE[1] - 0.001,
                 f"R{number(middle, 3)} ± {number(GROOVE[0], 1)} mm, nejmenší volná hloubka "
                 f"{number(bottom[groove].min(), 3)} mm")
    away_from_edges = inside & (radius > inner + 0.5) & (radius < outer - 0.5)
    thinnest = (top - bottom)[away_from_edges].min()
    report.check(f"{name}: nejmenší tloušťka desky", thinnest >= 1.2, f"{number(thinnest)} mm (nad drážkou)")
    return top


def check_table(report: Report, buildings: list[Building], table: Path) -> None:
    report.section("Tabulka půdorysů")
    sectors = {(b.belt, b.sector) for b in buildings}
    report.check("počty podle popisu", (len(buildings), len(sectors)) == (4364, 428),
                 f"{len(buildings)} staveb v {len(sectors)} sektorech, "
                 f"SHA-256 tabulky {hashlib.sha256(table.read_bytes()).hexdigest()[:16]}…")
    overlaps = 0
    for key in sectors:
        group = [b for b in buildings if (b.belt, b.sector) == key]
        overlaps += sum(min(p.r1, q.r1) - max(p.r0, q.r0) > 1e-6 and min(p.u1, q.u1) - max(p.u0, q.u0) > 1e-6
                        for i, p in enumerate(group) for q in group[:i])
    report.check("parcely se nepřekrývají", overlaps == 0, f"{overlaps} překryvů")
    narrow = min((b.narrow_end(depth, width), b.name) for b in buildings for depth, width, _ in b.steps())
    twins = min(min(0.64 * b.depth, 0.30 * (b.u1 - b.u0) * arc(SECTORS[b.belt], b.r0 + 0.18 * b.depth))
                for b in buildings if b.shape == "dvojvěží")
    smallest = min(narrow[0], twins, min(min(b.depth, (b.u1 - b.u0) * arc(SECTORS[b.belt], b.r0)) for b in buildings))
    report.check("nejmenší šířka stavby i stupně", smallest >= STAGE_MIN,
                 f"{number(smallest, 1)} m = {number(smallest * SCALE)} mm")


def check_landmarks(report: Report, tops: dict[str, np.ndarray], osa: np.ndarray, buildings: list[Building]) -> None:
    report.section("Kontrolní rozměry z popisu")

    def highest(ring: str, wanted) -> float:
        x, y = raster(EDGES[ring][1])
        r, angle = np.hypot(x, y) / SCALE, np.arctan2(x, y) % (2.0 * np.pi)
        return float(np.nanmax(np.where(wanted(r, angle), tops[ring], np.nan))) - STREET

    def in_sector(belt: str, sector: int):
        b, step = "ABCDEFGHIJKL".index(belt), 2.0 * np.pi / SECTORS["ABCDEFGHIJKL".index(belt)]
        return lambda r, t: (r // 500 == b) & (t // step == sector - 1)

    def expect(name: str, measured: float, wanted: float) -> None:
        report.check(name, abs(measured - wanted) <= 0.011, f"{number(measured)} mm nad ulicí")

    expect("střední věž, vrchol 10 mm", float(osa[:, :, 2].max()) - OSA_PIN - STREET, 10.0)
    expect("nejvyšší stavba v A4, 6 mm", highest("A", in_sector("A", 4)), 6.0)
    expect("nádraží D16, 4,8 mm", highest("A", in_sector("D", 16)), 4.8)
    expect("největší hangáry v K11, 1,4 mm", highest("C", in_sector("K", 11)), 1.4)
    lowest = min(b.top for b in buildings)
    report.check("nejnižší bloky, 0,4 mm", lowest == 20.0, f"{number(lowest * SCALE)} mm (výška z rastru viz výše)")

    x, _ = raster(EDGES["B"][1])
    angle = np.linspace(0.0, 2.0 * np.pi, 14400, endpoint=False)
    column = np.round((78.5 * np.sin(angle) - x[0, 0]) / STEP).astype(int)
    row = np.round((78.5 * np.cos(angle) - x[0, 0]) / STEP).astype(int)
    water = tops["B"][row, column] < STREET - 0.1
    fields = int((water & ~np.roll(water, 1)).sum())
    report.check("vodní pole mezi mosty, 64", fields == 64, f"{fields}")


def check_interface(report: Report, parts: dict[str, np.ndarray], v002: Path) -> None:
    report.section("Usazení na převodovce (díly z v002)")
    placed = {ring: solid(parts[ring] + np.array([0.0, 0.0, RING_TOP], np.float32)) for ring in "ABC"}
    osa = solid(parts["osa"] + np.array([0.0, 0.0, RING_TOP - OSA_PIN], np.float32))
    rings = {ring: solid(face_up(read_stl(v002 / f"ring_{ring}.stl"))) for ring in "ABC"}
    for ring in "ABC":
        shared = (placed[ring] ^ rings[ring]).volume()
        top = rings[ring].bounding_box()[5]
        report.check(f"reliéf {ring} leží na kruhu {ring} a neprotíná ho", shared < 0.01 and abs(top - RING_TOP) < 1e-3,
                     f"průnik {number(shared, 3)} mm³, vršek kruhu z = {number(top)} mm")
        count, radius = MAGNETS[ring]
        holes = [np.asarray(p) for p in rings[ring].slice(RING_TOP - 1.0).to_polygons()]
        centres = [(p.min(0) + p.max(0)) / 2.0 for p in holes if np.allclose(np.ptp(p, axis=0), 6.3, atol=0.05)]
        away = max(abs(float(np.hypot(*c)) - radius) for c in centres)
        report.check(f"drážka reliéfu {ring} leží nad magnety", len(centres) == count and away < 0.01,
                     f"{len(centres)} kapes Ø6,3 mm na R{number(radius, 3)} mm, odchylka {number(away, 3)} mm")
        washers = (Manifold.cylinder(WASHER[1], radius + WASHER[0], -1.0, 720)
                   - Manifold.cylinder(WASHER[1], radius - WASHER[0], -1.0, 720)).translate((0.0, 0.0, RING_TOP))
        shared = (placed[ring] ^ washers).volume()
        report.check(f"podložky projdou drážkou {ring} v každém natočení", shared < 0.01,
                     f"podložka Ø7 × {number(WASHER[1])} mm po celém obvodu, průnik {number(shared, 3)} mm³")

    reach = {ring: np.hypot(parts[ring][:, :, 0], parts[ring][:, :, 1]) for ring in "ABC"}
    first = float(reach["B"].min() - reach["A"].max()), float(reach["C"].min() - reach["B"].max())
    # the inner edge of a ring is a polygon, its chords come closer than its corners
    report.check("mezery mezi díly při otáčení", min(first) >= 0.99, " a ".join(number(v, 3) for v in first) + " mm")
    outer = float(reach["C"].max())
    frame = min(float(np.hypot(*face_up(read_stl(f))[:, :, :2].reshape(-1, 2).T).min())
                for f in v002.glob("corner_cover*.stl"))
    report.check("reliéf C nepřesahuje kruh C a míjí rám", outer <= 120.0005 and frame - outer >= 0.45,
                 f"R{number(outer, 3)} mm, rám začíná na R{number(frame, 3)} mm")
    shared = [(osa ^ placed["A"]).volume(), (osa ^ rings["A"]).volume()]
    report.check("střední věž neprotíná reliéf A ani kruh A", max(shared) < 0.01,
                 f"průnik {number(shared[0], 3)} a {number(shared[1], 3)} mm³")
    gap = osa.translate((0.0, 0.0, 0.05)).min_gap(rings["A"], 1.0)
    report.check("vůle čepu věže v otvoru pro imbus", 0.1 <= gap <= 0.2, f"{number(gap, 3)} mm na stranu")
    seat = (osa.translate((0.0, 0.0, -0.05)) ^ placed["A"]).volume()
    report.check("věž stojí osazením v reliéfu A", seat > 0.1 and abs(osa.bounding_box()[5] - 24.92) < 0.01,
                 f"vrchol sestavy z = {number(osa.bounding_box()[5])} mm")


def main() -> int:
    parser = argparse.ArgumentParser(description="Nezávislá kontrola vyexportovaného reliéfu.")
    parser.add_argument("table", type=Path, help="tabulka půdorysů (CSV)")
    parser.add_argument("--exports", type=Path, default=REPO / "Relief" / "exports")
    parser.add_argument("--report", type=Path, default=REPO / "Relief" / "reports" / "verification_report.md")
    args = parser.parse_args()

    report = Report()
    with open(args.table, encoding="utf-8-sig", newline="") as stream:
        buildings = [Building(row) for row in csv.DictReader(stream, delimiter=";")]
    grouped: dict[tuple[int, int], list[Building]] = {}
    for building in buildings:
        grouped.setdefault((building.belt, building.sector), []).append(building)
    check_table(report, buildings, args.table)

    report.section("Soubory STL")
    parts = {name: read_stl(args.exports / f"relief_{name}.stl")
             for name in ("A", "B", "C", "osa", "A_test_segment", "B_test_segment", "C_test_segment")}
    for name, triangles in parts.items():
        body = solid(triangles)
        size = np.ptp(triangles.reshape(-1, 3), axis=0)
        report.check(f"relief_{name}.stl", body.status() == Error.NoError and body.volume() > 0.0
                     and len(body.decompose()) == 1 and triangles[:, :, 2].min() == 0.0,
                     f"uzavřená síť, {len(body.decompose())} těleso, {number(body.volume() / 1000.0)} cm³, "
                     + " × ".join(number(v, 1) for v in size) + " mm")

    report.section("Povrch města proti popisu a tabulce")
    tops = {ring: check_surface(report, f"reliéf {ring}", ring, parts[ring], grouped) for ring in "ABC"}
    report.section("Zkušební klín: jen celé stavby, jinak stejné kontroly")
    for ring in "ABC":
        check_surface(report, f"klín {ring}", ring, parts[f"{ring}_test_segment"], grouped, WEDGE)

    check_landmarks(report, tops, parts["osa"], buildings)
    check_interface(report, parts, REPO / "v002" / "exports")

    report.section("Hotové verze zůstaly beze změny")
    for name, listing, folder in (("v001", REPO / "docs" / "v001_SHA256SUMS.txt", REPO),
                                  ("v002", REPO / "v002" / "SHA256SUMS.txt", REPO / "v002")):
        count, wrong = checksums(listing, folder)
        report.check(f"složka {name}", not wrong, f"{count} souborů, odlišné {len(wrong)}")

    result = "PASS" if not report.failed else "FAIL"
    head = ["# Kontrolní report – reliéf města 1 : 50 000", "",
            f"**Celkový výsledek automatických kontrol: {result}** ({report.count} kontrol, {report.failed} neprošlo)", "",
            "Kontroly běží nad hotovými soubory STL ze složky `exports/` a nad díly z `v002/exports/`. Vytvořil je "
            "`src/verify_relief.py`, který s generátorem nesdílí žádný kód: předepsanou výšku počítá v rastru po "
            "0,1 mm přímo z tabulky a z popisu tvarů a porovnává ji s povrchem STL při pohledu shora "
            "(tolerance 0,02 mm do strany a 0,01 mm na výšku).", "",
            "Výpočet nic neříká o tom, jak díly vyjdou z tiskárny a jak silně drží magnety."]
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text("\n".join(head + report.lines) + "\n", encoding="utf-8", newline="\n")
    print(f"\n{result}: {report.count} kontrol, {report.failed} neprošlo")
    return 1 if report.failed else 0


if __name__ == "__main__":
    sys.exit(main())
