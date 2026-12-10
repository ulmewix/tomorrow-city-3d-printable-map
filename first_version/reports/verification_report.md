# Technický kontrolní report – Město zítřka V6

**Celkový výsledek automatických kontrol: PASS**

## Převod a ozubení

- Evolventní ozubení: modul 1.25 mm, tlakový úhel 20°, profilový posun 0.
- Celková tangenciální vůle jednoho záběru: 0.30 mm.
- A36 → P18 → B(in)72 → B(out)88 → P44 → C176.
- Převod A:B:C = +4:-2:+1.
- Při C = +360° vychází B = -720° a A = +1440°.
- Osová kružnice malých mezikol: R = 33.75 mm.
- Osová kružnice velkých mezikol: R = 82.50 mm.

## Rozměry a vůle

- Základna: 248.0 × 248.0 × 4.0 mm; V6: čtyři rohové výkusy 28.0 × 28.0 mm.
- V6: dva šrouby M3 na každý kryt, souřadnice v první čtvrtině ((110.0, 70.0), (70.0, 110.0)); ostatní čtvrtiny otočené o 90°, 180° a 270°.
- Vnější rám: 280.0 × 280.0 mm, čtyři samostatně tisknutelné čtvrtiny.
- V5: spodní podpěrný lem krytů šířky 10.0 mm sahá do z=0, shodně se základnou; mezera k jejímu boku je 6.0 mm.
- V5: poloměry magnetových kapes A/B/C: 19.875 / 60.000 / 100.125 mm.
- Pohledový průměr C: Ø 240.0 mm.
- Celková výška sestavy: 12.9 mm.
- Šířka ozubení: 5.0 mm.
- Svislá vůle nad mezikoly: 0.50 mm.
- Osy / otvory mezikol: Ø 6.0 / Ø 6.5 mm.
- Kruhová vedení A/B/C: R 14.0 / 50.0 / 115.0 mm; radiální vůle 0.20 mm na stranu, svislá vůle 0.30 mm.
- Horní otvor A: šestihran 6.3 mm přes plochy, hloubka 4.0 mm, pro imbus 6 mm.
- Pohledové mezery: A–B 0.5 mm, B–C 0.5 mm.

## Výsledky kontrol

| Kontrola | Stav | Hodnota / poznámka |
|---|---:|---|
| `kinematic_ratio` | PASS | [4.0, -2.0, 1.0] |
| `one_turn_of_C` | PASS | {"A_deg": 1440.0, "B_deg": -720.0, "C_deg": 360.0} |
| `center_distances` | PASS | {"A_to_small_idler": 33.75, "small_idler_to_B_internal": 33.75, "B_to_large_idler": 82.5, "large_idler_to_C_internal": 82.5} |
| `six_idler_phase_compatibility` | PASS | {"stage_AB": 18.0, "stage_BC": 44.0} |
| `explicit_tooth_phase` | PASS | 8.928943354902097e-14 |
| `static_mesh_clearance` | PASS | {"A_small": 0.14229635180524192, "Binner_small": 0.14048364531528443, "Bouter_large": 0.14118210742691717, "Cinner_large": 0.14081121906911145} |
| `dynamic_gear_collision` | PASS | {"max_overlap_area_mm2": 0.0, "samples": 385, "fine_samples_per_contact_period": 64} |
| `rotating_connector_clearances` | PASS | {"A_cap_to_small_idlers": 0.75, "B_cap_to_small_idlers": 0.6000000000000014, "B_cap_to_large_idlers": 0.6000000000000014, "C_collar_to_large_idlers": 0.75} |
| `vertical_idler_clearance` | PASS | 0.5 |
| `axle_to_top_clearance` | PASS | 0.25 |
| `v4_map_surface_boundaries` | PASS | {"A": 39.75, "B": 39.5, "C": 39.75} |
| `visible_gaps` | PASS | {"A_to_B": 0.5, "B_to_C": 0.5} |
| `circular_guide_clearance` | PASS | {"radial_each_side": 0.20000000000000007, "vertical": 0.30000000000000004} |
| `circular_guide_safe_zones` | PASS | {"A_inner_material": true, "B_between_idlers": true, "C_outside_large_idlers": true} |
| `top_hex_socket` | PASS | {"across_flats_mm": 6.3, "depth_mm": 4.0, "screw_tip_clearance_mm": 0.9000000000000004} |
| `worst_case_adjacent_top_gap` | PASS | {"nominal_gap_mm": 0.5, "relative_excursion_mm": 0.40000000000000013, "remaining_gap_mm": 0.09999999999999987} |
| `v1_axles_and_bores` | PASS | {"axle_diameter_mm": 6.0, "bore_diameter_mm": 6.5} |
| `idler_quantity_and_separation` | PASS | {"small_count": 6, "large_count": 6, "small_tip_envelope_gap_mm": 8.75, "large_tip_envelope_gap_mm": 25.0, "cross_stage_tip_envelope_gap_mm": 7.5} |
| `mechanical_upside_down_capture` | PASS | Positive geometric capture chain A/C -> B and fixed corners -> C; not a strength test |
| `magnet_pockets` | PASS | {"nominal_mm": [6.0, 2.0], "pocket_mm": [6.3, 2.1], "counts": [4, 8, 12], "radii_mm": [19.875, 60.0, 100.125], "minimum_top_plate_roof_mm": 0.8999999999999999} |
| `v5_centred_magnet_pockets` | PASS | [19.875, 60.0, 100.125] |
| `v5_outer_skirt_to_base_clearance` | PASS | {"width_mm": 10.0, "side_gap_to_base_mm": 6.0} |
| `frame_and_mounts` | PASS | {"frame_side_mm": 280.0, "pins_per_corner": 3, "bolts_per_corner": 2, "internal_ticks_per_corner": 8, "shared_boundary_directions": 4, "unique_directions": 36} |
| `v6_notches_and_relocated_mounts` | PASS | Corner cutouts and eight matching M3 mounts preserve guides and locating pins |
| `support_free_print_bridges` | PASS | {"A_radial": 3.25, "B_inner_radial": 3.1000000000000014, "B_outer_radial": 3.1000000000000014, "C_inner_radial": 3.25} |
| `occ_valid_base` | PASS | {"valid": true, "solid_count": 1, "bbox_mm": {"x": 248.0, "y": 248.0, "z": 9.6500001, "xmin": -124.0, "ymin": -124.0, "zmin": 0.0}, "volume_mm3": 237569.52519343843} |
| `occ_valid_ring_A` | PASS | Re-imported STEP: OpenCascade validity and connected solid count |
| `occ_valid_ring_B` | PASS | {"valid": true, "solid_count": 1, "bbox_mm": {"x": 163.5, "y": 163.5, "z": 8.5, "xmin": -81.75, "ymin": -81.75, "zmin": 0.0}, "volume_mm3": 61177.72973094322} |
| `occ_valid_ring_C` | PASS | {"valid": true, "solid_count": 1, "bbox_mm": {"x": 244.0, "y": 244.0, "z": 8.5, "xmin": -122.0, "ymin": -122.0, "zmin": 0.0}, "volume_mm3": 111455.68494505895} |
| `occ_valid_idler_small` | PASS | Re-imported STEP: OpenCascade validity and connected solid count |
| `occ_valid_idler_large` | PASS | Re-imported STEP: OpenCascade validity and connected solid count |
| `occ_valid_center_retainer` | PASS | Re-imported STEP: OpenCascade validity and connected solid count |
| `occ_valid_corner_cover` | PASS | Re-imported STEP: OpenCascade validity and connected solid count |
| `base_bounding_box` | PASS | {"x_mm": 248.0, "y_mm": 248.0} |
| `assembly_height` | PASS | 12.9 |
| `stl_manifold_base` | PASS | Watertight, consistently wound, single connected printable STL |
| `stl_manifold_ring_A` | PASS | Watertight, consistently wound, single connected printable STL |
| `stl_manifold_ring_B` | PASS | Watertight, consistently wound, single connected printable STL |
| `stl_manifold_ring_C` | PASS | Watertight, consistently wound, single connected printable STL |
| `stl_manifold_idler_small` | PASS | Watertight, consistently wound, single connected printable STL |
| `stl_manifold_idler_large` | PASS | Watertight, consistently wound, single connected printable STL |
| `stl_manifold_center_retainer` | PASS | Watertight, consistently wound, single connected printable STL |
| `stl_manifold_corner_cover` | PASS | {"watertight": true, "winding_consistent": true, "body_count": 1, "connected_components": 1, "faces": 6830, "vertices": 3413, "volume_mm3": 82445.82915206577, "file_bytes": 341584} |
| `all_parts_fit_print_bed` | PASS | 248.0 |

## Nezávislé doplňkové kontroly

- Shoda zubových profilů s V3: PASS. Podrobnosti: `gear_preservation.json`.
- Průniky řezů exportovanými STL sestavy: PASS; 7625 testů, maximum překrytí 0.000000 mm². Podrobnosti: `assembly_sections.json`.
- Rozsah změn proti V5: PASS. Podrobnosti: `v5_v6_scope.json`.

## Zajištění a konstrukční kompromisy

Pohledové hranice jsou R39,75 / R40,25–79,75 / R80,25–120 mm. Nominální hranice R40/R80 se posunuly o 0,25 mm na obě strany, aby vznikly mezery 0,50 mm; šířky polí jsou 39,75 / 39,50 / 39,75 mm. Evolventní profily, modul, počty zubů, výška ozubení a osové vzdálenosti jsou zachované.

B drží dva spodní 2mm pásy pod horními lemy A/C; nominální překrytí je 1,50 mm a svislá vůle 0,30 mm. C drží spodní vnější lem překrytý rámem. A drží zespodu otočná tištěná podložka a šroub M3×8 s maticí. Podložka se utahuje pouze proti náboji A; základnu nesmí sevřít. Její svislá vůle je 0,30 mm. Rám má 12 vodicích pinů a osm šroubů M3×10 s maticemi.

Kapsy pro 24 magnetů 6×2 mm mají Ø6,30 mm a hloubku 2,10 mm. Počty A/B/C: 4/8/12. Jde o lepené kapsy, nikoli o garantovaný lisovaný spoj. Mapové díly potřebují protikusy: magnety nebo ocelové podložky.

Středový šroub zabírá původní rezervu pro budoucí pohon zespodu; horní imbus 6 mm zůstává. Zajištění proti vypadnutí je geometrické, nikoli zkouška pevnosti. V6 nebyla fyzicky vytištěna a vyzkoušena. Kontrola ozubení používá vzorkování pohybu, nikoli formální důkaz bezkoliznosti ve všech reálných tiskových odchylkách.

## Tisk

- STL A, B, C a rohového krytu jsou již otočena horní stranou na podložku.
- Základna, mezikola a středová zajišťovací podložka jsou v STL v přímé tiskové poloze.
- Doporučení pro první prototyp: tryska 0,4 mm; vrstva 0,20 mm; 4 perimetry; 5 horních/spodních vrstev; 20–30 % gyroid; PLA nebo PETG.
- Podpěry nejsou u výchozích STL zamýšleny. V náhledu sliceru ověřte kapsy magnetů, drážky a krátká přemostění; podle tiskárny upravte rychlost mostů. Základna 248 mm má na 250mm podložce rezervu pouze 1 mm na každé straně, proto nepoužívejte vnější brim.
- Vytisknout: základna 1×, A 1×, B 1×, C 1×, malé mezikolo 6×, velké mezikolo 6×, středová podložka 1×, rohový kryt 4×.
