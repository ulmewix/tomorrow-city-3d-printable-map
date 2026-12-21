# Kontrolní report – Město zítřka v002 „rohová klička“

**Celkový výsledek automatických kontrol: PASS** (75 kontrol, 0 neprošlo)

Kontroly běží nad soubory ve složce `exports/` (zpětně načtené STEP, načtené STL), ne nad tvary v paměti. Vytvořil je `src/build_v002.py`.

## Pohon

- Terč s pastorkem z=11 → mezikolo z=15 → vnější ozubení kruhu C z=198, modul 1.2 mm, tlakový úhel 20°.
- Převod 198/11 = 18: jedna otáčka kličky = 1/18 otáčky C = 20° = dvě herní hodiny (jedna herní hodina = 1/36 otáčky C = jedna značka rámu).
- Smysl otáčení terče a kruhu C je stejný.
- Osa mezikola R128.000 mm, osa terče R144.005 mm, obě na úhlopříčce 45°.
- Terč je ve dvou variantách na výběr, tiskne se jedna z nich: `crank_dial_v001` s důlkem a kolíkem kličky, `crank_dial_v002` bez kolíku se 6 žebry. Pastorek, přírubu a otvor pro osu mají stejné. Soubory sestavy ukazují V001.
- Rohové kryty jsou ve dvou sadách na výběr a rám je celý z jedné z nich: `corner_cover_v001` a `corner_cover_crank_v001` s tupým stykem a spárou 0.4 mm (obyčejný kryt je soubor `corner_cover` z v001), nebo `corner_cover_v002` a `corner_cover_crank_v002` bez spáry, se zámkem puzzle na každém styku (výstupek Ø8 mm, krček zaoblený u krytu r1 mm, vůle zámku 0.1 mm dokola). Soubory sestavy ukazují V001.
- Zmrazené ozubení modulu 1,25 mm (A36/P18/B72, B88/P44/C176) se nemění; nové ozubení je samostatné.

## Výsledky kontrol


### Nezměněné části

| Kontrola | Stav | Hodnota / poznámka |
|---|---:|---|
| `v001_slozka_beze_zmeny` | PASS | {"souboru": 54, "odlisne": []} |
| `prevzate_dily_shodne_po_bajtech_s_v001` | PASS | {"souboru": 16, "odlisne": [], "jine_jmeno_nez_ve_v001": {"corner_cover_v001": "corner_cover"}} |
| `generator_city_of_tomorrow_shodny_po_bajtech_s_v001` | PASS | "7ff3a3be6726b54208d1eeb6bc47631d0801012c1fccabacc5c740480d3d0fc4" |
| `zmrazene_ozubeni_verify_frozen_gears` | PASS | "Protected gear comparison: PASS" |
| `exporty_odpovidaji_SHA256SUMS` | PASS | {"souboru": 38, "odlisne": []} |

### Nové ozubení pohonu

| Kontrola | Stav | Hodnota / poznámka |
|---|---:|---|
| `prevod_klicka_C` | PASS | {"zuby_pastorek_mezikolo_C": [11, 15, 198], "otacek_klicky_na_otacku_C": 18.0, "pootoceni_C_na_otacku_klicky_deg": 20.0, "hernich_hodin_na_otacku_klicky": 2.0} |
| `smysl_otaceni_klicka_a_C_shodny` | PASS | "mezikolo obrací smysl dvakrát: terč po směru = C po směru" |
| `osova_vzdalenost_mezikolo_C_je_R_koliku_ramu` | PASS | {"mm": 128.0, "posunuti_profilu_mezikola": 0.1676} |
| `zaber_mezikolo_C` | PASS | {"osova_vzdalenost_mm": 128.0, "pracovni_uhel_zaberu_deg": 20.2445, "soucinitel_trvani_zaberu": 1.6317, "rezerva_evolventy_mm": [0.0044, 0.7023], "hlavova_vule_mm": [0.2988, 0.2988]} |
| `zaber_pastorek_mezikolo` | PASS | {"osova_vzdalenost_mm": 16.0047, "pracovni_uhel_zaberu_deg": 23.6617, "soucinitel_trvani_zaberu": 1.3402, "rezerva_evolventy_mm": [0.0109, 0.1004], "hlavova_vule_mm": [0.2635, 0.2635]} |
| `sirka_hlavy_zubu_mm` | PASS | {"pastorek": 0.3922, "mezikolo": 0.5167, "C": 0.8376} |
| `modul_a_tlakovy_uhel` | PASS | {"modul_mm": 1.2, "uhel_deg": 20.0, "C_hlavovy_R_mm": 120.0, "C_patni_R_mm": 117.3, "ztenceni_zubu_na_kolo_mm": 0.15} |
| `rezny_nastroj_C_odpovida_profilu_ozubeni` | PASS | {"rozdil_ploch_mm2": 0.1453, "poznamka": "rozdíl je jen tětiva válcové hlavy zubu"} |
| `staticka_bocni_vule_zubu` | PASS | {"prekryv_pastorek_mezikolo_mm2": 0.0, "prekryv_mezikolo_C_mm2": 0.0, "mezera_pastorek_mezikolo_mm": 0.1428, "mezera_mezikolo_C_mm": 0.1423} |
| `dynamicky_zaber_jemne_jedna_roztec` | PASS | {"prekryv_pastorek_mezikolo_mm2": 0.0, "prekryv_mezikolo_C_mm2": 0.0, "mezera_pastorek_mezikolo_mm": 0.141, "mezera_mezikolo_C_mm": 0.141, "poloh": 129} |
| `dynamicky_zaber_vsech_990_kombinaci_zubu` | PASS | {"prekryv_pastorek_mezikolo_mm2": 0.0, "prekryv_mezikolo_C_mm2": 0.0, "mezera_pastorek_mezikolo_mm": 0.1426, "mezera_mezikolo_C_mm": 0.1422, "poloh": 2970} |
| `zaber_bez_prekryvu_pri_zmene_osove_vzdalenosti_-0.2_az_+0.4_mm` | PASS | {"zmena_mm: [prekryv_mm2, mezera_mm]": {"-0.3": {"pastorek_mezikolo": [0.0163, 0.0], "mezikolo_C": [0.0001, 0.0]}, "-0.2": {"pastorek_mezikolo": [0.0, 0.0625], "mezikolo_C": [0.0, 0.0706]}, "-0.1": {"pastorek_mezikolo": [0.0, 0.1015], "mezikolo_C": [0.0, 0.1063]}, "+0.1": {"pastorek_mezikolo": [0.0, 0.1818], "mezikolo_C": [0.0, 0.1758]}, "+0.2": {"pastorek_mezikolo": [0.0, 0.2239], "mezikolo_C": [0.0, 0.2107]}, "+0.4": {"pastorek_mezikolo": [0.0, 0.3115], "mezikolo_C": [0.0, 0.2814]}}} |

### Rozsah změn proti v001 – kruh C

| Kontrola | Stav | Hodnota / poznámka |
|---|---:|---|
| `ring_C_nic_nepridano` | PASS | {"pridano_mm3": 0.0} |
| `ring_C_ubrano_jen_198_zubovych_mezer_v_pasu` | PASS | {"mezer": 198, "ubrano_mm3": 4265.5397, "objem_mezery_mm3": [21.5431, 21.5431], "R_mm": [117.3, 120.0], "z_dilu_mm": [1.4, 5.5], "povoleny_pas": {"R_mm": [117.3, 120.0], "z_dilu_mm": [1.4, 5.5]}} |
| `ring_C_objem` | PASS | {"v001_mm3": 111455.6849, "v002_mm3": 107190.1452} |
| `zkusebni_segment_je_vysec_noveho_ring_C` | PASS | {"rozdil_mm3": 0.0, "objem_mm3": 5937.3563} |

### Rozsah změn proti v001 – kryt s kličkou

| Kontrola | Stav | Hodnota / poznámka |
|---|---:|---|
| `kryt_s_klickou_nic_nepridano` | PASS | {"pridano_mm3": 0.0} |
| `kryt_s_klickou_ubrano_jen_v_dutine_pohonu` | PASS | {"ubrano_mm3": 12025.2798, "mimo_dutinu_mm3": 0.0} |
| `kryt_s_klickou_rozhrani_beze_zmeny` | PASS | {"sond": 13, "nejvetsi_rozdil_mm3": 0.0, "sondy": ["otvor_a_zahloubeni_sroubu_1", "otvor_a_zahloubeni_sroubu_2", "otvor_koliku_20", "otvor_koliku_70", "spodni_lemy_pod_z3.9", "znacka_10", "znacka_20", "znacka_30", "znacka_40", "znacka_50", "znacka_60", "znacka_70", "znacka_80"]} |

### Exportované soubory

| Kontrola | Stav | Hodnota / poznámka |
|---|---:|---|
| `STEP_ring_C` | PASS | {"validni": true, "solidu": 1, "ploch": 5847, "objem_mm3": 107190.1452, "rozmery_mm": [244.0, 244.0, 8.5], "odpovida_zdroji": true} |
| `STL_ring_C` | PASS | {"uzavreny": true, "teles": 1, "trojuhelniku": 36514, "objem_mm3": 107179.5057, "rozdil_objemu_proti_STEP_procent": -0.0099, "rozmery_v_tiskove_poloze_mm": [244.0, 243.9518, 8.5], "odchylka_obrysu_od_STEP_mm": 0.0241} |
| `STEP_corner_cover_crank_v001` | PASS | {"validni": true, "solidu": 1, "ploch": 84, "objem_mm3": 70399.8523, "rozmery_mm": [139.8, 139.8, 12.9], "odpovida_zdroji": true} |
| `STL_corner_cover_crank_v001` | PASS | {"uzavreny": true, "teles": 1, "trojuhelniku": 8692, "objem_mm3": 70420.3242, "rozdil_objemu_proti_STEP_procent": 0.0291, "rozmery_v_tiskove_poloze_mm": [139.8, 139.8, 12.9], "odchylka_obrysu_od_STEP_mm": 0.0} |
| `STEP_crank_chassis` | PASS | {"validni": true, "solidu": 1, "ploch": 38, "objem_mm3": 4314.4207, "rozmery_mm": [56.2267, 56.2267, 7.2], "odpovida_zdroji": true} |
| `STL_crank_chassis` | PASS | {"uzavreny": true, "teles": 1, "trojuhelniku": 7732, "objem_mm3": 4314.6836, "rozdil_objemu_proti_STEP_procent": 0.0061, "rozmery_v_tiskove_poloze_mm": [56.2255, 56.2255, 7.2], "odchylka_obrysu_od_STEP_mm": 0.0009} |
| `STEP_crank_idler` | PASS | {"validni": true, "solidu": 1, "ploch": 455, "objem_mm3": 549.16, "rozmery_mm": [20.6256, 20.736, 3.2], "odpovida_zdroji": true} |
| `STL_crank_idler` | PASS | {"uzavreny": true, "teles": 1, "trojuhelniku": 3380, "objem_mm3": 549.2492, "rozdil_objemu_proti_STEP_procent": 0.0162, "rozmery_v_tiskove_poloze_mm": [20.6256, 20.736, 3.2], "odchylka_obrysu_od_STEP_mm": 0.0} |
| `STEP_crank_dial_v001` | PASS | {"validni": true, "solidu": 1, "ploch": 341, "objem_mm3": 3488.3667, "rozmery_mm": [38.0, 38.0, 6.4], "odpovida_zdroji": true} |
| `STL_crank_dial_v001` | PASS | {"uzavreny": true, "teles": 1, "trojuhelniku": 4476, "objem_mm3": 3487.5743, "rozdil_objemu_proti_STEP_procent": -0.0227, "rozmery_v_tiskove_poloze_mm": [38.0, 37.9925, 6.4], "odchylka_obrysu_od_STEP_mm": 0.0038} |
| `STEP_crank_dial_v002` | PASS | {"validni": true, "solidu": 1, "ploch": 380, "objem_mm3": 4814.8753, "rozmery_mm": [38.0, 38.0, 10.4], "odpovida_zdroji": true} |
| `STL_crank_dial_v002` | PASS | {"uzavreny": true, "teles": 1, "trojuhelniku": 3456, "objem_mm3": 4813.9298, "rozdil_objemu_proti_STEP_procent": -0.0196, "rozmery_v_tiskove_poloze_mm": [38.0, 37.9925, 10.4], "odchylka_obrysu_od_STEP_mm": 0.0038} |
| `STEP_crank_pin` | PASS | {"validni": true, "solidu": 1, "ploch": 9, "objem_mm3": 818.5137, "rozmery_mm": [11.0, 11.0, 16.2], "odpovida_zdroji": true} |
| `STL_crank_pin` | PASS | {"uzavreny": true, "teles": 1, "trojuhelniku": 3630, "objem_mm3": 818.2282, "rozdil_objemu_proti_STEP_procent": -0.0349, "rozmery_v_tiskove_poloze_mm": [11.0, 10.9978, 16.2], "odchylka_obrysu_od_STEP_mm": 0.0011} |
| `STEP_ring_C_test_segment` | PASS | {"validni": true, "solidu": 1, "ploch": 234, "objem_mm3": 5937.3563, "rozmery_mm": [76.1652, 76.1652, 8.5], "odpovida_zdroji": true} |
| `STL_ring_C_test_segment` | PASS | {"uzavreny": true, "teles": 1, "trojuhelniku": 1530, "objem_mm3": 5945.1959, "rozdil_objemu_proti_STEP_procent": 0.132, "rozmery_v_tiskove_poloze_mm": [76.1652, 76.1652, 8.5], "odchylka_obrysu_od_STEP_mm": 0.0} |
| `STEP_corner_cover_v002` | PASS | {"validni": true, "solidu": 1, "ploch": 107, "objem_mm3": 82477.6198, "rozmery_mm": [149.5, 140.0, 12.9], "odpovida_zdroji": true} |
| `STL_corner_cover_v002` | PASS | {"uzavreny": true, "teles": 1, "trojuhelniku": 13098, "objem_mm3": 82498.459, "rozdil_objemu_proti_STEP_procent": 0.0253, "rozmery_v_tiskove_poloze_mm": [149.4996, 140.0, 12.9], "odchylka_obrysu_od_STEP_mm": 0.0004} |
| `STEP_corner_cover_crank_v002` | PASS | {"validni": true, "solidu": 1, "ploch": 132, "objem_mm3": 70452.34, "rozmery_mm": [149.5, 140.0, 12.9], "odpovida_zdroji": true} |
| `STL_corner_cover_crank_v002` | PASS | {"uzavreny": true, "teles": 1, "trojuhelniku": 14964, "objem_mm3": 70471.9389, "rozdil_objemu_proti_STEP_procent": 0.0278, "rozmery_v_tiskove_poloze_mm": [149.4996, 140.0, 12.9], "odchylka_obrysu_od_STEP_mm": 0.0004} |

### Roh s kličkou v sestavě

| Kontrola | Stav | Hodnota / poznámka |
|---|---:|---|
| `zaber_3D_na_exportovanych_dilech` | PASS | {"prekryv_mm3": 0.0, "mezera_pastorek_mezikolo_mm": 0.1423, "mezera_mezikolo_C_mm": 0.1419, "poloh_v_jedne_rozteci": 8} |
| `otacka_terce_bez_kolize` | PASS | {"prekryv_mm3": 0.0, "terc_kryt_mm": 0.2828, "kolik_kryt_mm": 1.5, "terc_ring_C_mm": 5.0028, "poloh": 12} |
| `vule_k_okolnim_dilum_mm` | PASS | {"mezikolo_kryt": 0.3, "mezikolo_zakladna_hranata": 2.153, "mezikolo_zakladna_zaoblena": 2.153, "terc_zakladna_hranata": 2.4, "terc_zakladna_zaoblena": 2.4, "desticka_ring_C": 0.5, "desticka_sroub_1": 0.5, "desticka_sroub_2": 0.5, "desticka_matice_1": 1.4, "desticka_matice_2": 1.4, "desticka_sousedni_kryt_90": 65.8811, "desticka_sousedni_kryt_270": 65.8811, "kryt_ring_C": 0.35, "kryt_sousedni_kryt_90": 0.4, "kryt_sousedni_kryt_270": 0.4} |
| `dosedajici_dily_bez_prekryvu_mm3` | PASS | {"desticka_zakladna_hranata": 0.0, "desticka_zakladna_zaoblena": 0.0, "desticka_kryt": 0.0, "mezikolo_desticka": 0.0, "terc_desticka": 0.0, "kolik_terc": 0.0, "kryt_zakladna_hranata": 0.0, "kryt_zakladna_zaoblena": 0.0, "kryt_sroub_1": 0.0, "kryt_sroub_2": 0.0} |
| `bocni_vule_ulozeni_mm` | PASS | {"namereno": {"desticka_v_krytu_bocne": 0.2, "mezikolo_na_sloupku_radialne": 0.25, "terc_na_ose_radialne": 0.25, "kolik_v_terci_radialne": 0.1}, "ocekavano": {"desticka_v_krytu_bocne": 0.2, "mezikolo_na_sloupku_radialne": 0.25, "terc_na_ose_radialne": 0.25, "kolik_v_terci_radialne": 0.1}} |
| `zajisteni_a_vule_volnych_dilu` | PASS | {"terc_zdvih_0.35_volny": true, "terc_zdvih_0.45_zadrzen_krytem": true, "mezikolo_zdvih_0.15_volny": true, "mezikolo_zdvih_0.25_zadrzeno_tercem": true, "desticka_k_C_o_0.05_zastavi_kolik_zakladny": true, "desticka_od_C_o_0.15_volna": true, "desticka_od_C_o_0.25_zadrzena_krytem": true} |
| `montazni_draha_jednotky_bez_kolize` | PASS | {"nejvetsi_prekryv_mm3": 0.0, "kroku": 22, "vysunuti_od_kruhu_mm": 2.9, "vule_na_zacatku_zasouvani_mm": {"mezikolo_ring_C": 0.5821, "mezikolo_kolik_zakladny": 0.1836}} |
| `nasazeni_krytu_shora_bez_kolize` | PASS | {"nejvetsi_prekryv_mm3": 0.0, "kroku": 12} |
| `nove_dily_mimo_puvodni_mechanismus` | PASS | {"nejmensi_R_novych_dilu_mm": {"mezikolo": 117.5988, "terc": 125.0047, "desticka": 122.5}, "vnitrni_ozubeni_C176_konci_na_R_mm": 111.5625, "velka_mezikola_dosahuji_R_mm": 111.25} |

### Terč V002 se žebry

| Kontrola | Stav | Hodnota / poznámka |
|---|---:|---|
| `terc_V002_pod_licem_shodny_s_V001_az_na_dulek` | PASS | {"ubrano_mm3": 0.0, "pridano_mm3": 52.122, "pridano_mimo_dulek_mm3": 0.0, "dulek_nezaplnen_mm3": 0.0} |
| `terc_V002_zebra_podle_rozmeru` | PASS | {"zeber": 6, "vyska_nad_licem_mm": 4.0, "sirka_hrbetu_mm": 3.0, "nabeh_u_paty_mm": 1.0, "srazeni_hran_hrbetu_mm": 0.4, "nejvetsi_R_mm": 18.0, "objem_zeber_mm3": 1274.3866, "rozdil_po_otoceni_o_jedno_zebro_mm3": 0.0, "rez_ve_vysce_mm: [plocha_mm2, ocekavano_mm2]": {"0.5": [389.5401, 389.5402], "2.0": [300.2419, 300.2419], "3.8": [262.9926, 262.9926]}, "hrbety_nad_horni_plochou_ramu_mm": 3.9} |
| `terc_V002_otacka_bez_kolize` | PASS | {"prekryv_mm3": 0.0, "terc_kryt_mm": 0.2828, "terc_ring_C_mm": 5.0028, "poloh": 12} |
| `terc_V002_ulozeni_a_zajisteni` | PASS | {"prekryv_s_destickou_mm3": 0.0, "na_ose_radialne_mm": 0.25, "k_zakladne_hranate_mm": 2.4, "k_zakladne_zaoblene_mm": 2.4, "terc_zdvih_0.35_volny": true, "terc_zdvih_0.45_zadrzen_krytem": true, "mezikolo_zdvih_0.15_volny": true, "mezikolo_zdvih_0.25_zadrzeno_tercem": true} |
| `terc_V002_montaz_bez_kolize` | PASS | {"s_jednotkou_nejvetsi_prekryv_mm3": 0.0, "kroku_jednotky": 23, "kryt_shora_nejvetsi_prekryv_mm3": 0.0, "kroku_krytu": 13, "poloh_terce_pod_krytem": 2} |

### Rohové kryty V002 bez spáry, se zámkem puzzle

| Kontrola | Stav | Hodnota / poznámka |
|---|---:|---|
| `kryty_V002_zmena_jen_na_koncich_a_v_miste_zamku` | PASS | {"kryt": {"pridano_mm3": 750.4357, "ubrano_mm3": 697.9479, "pridano_mimo_vystupek_a_konce_mm3": 0.0, "ubrano_mimo_vyrez_mm3": 0.0, "zmena_blize_nez_R126.4_mimo_konce_mm3": 0.0, "doplneny_konec_mimo_zamek: [nalezeno_mm3, ocekavano_mm3]": {"konec_s_vyrezem": [19.7871, 19.7873], "konec_s_vystupkem": [19.7871, 19.7873]}}, "kryt_s_klickou": {"pridano_mm3": 750.4357, "ubrano_mm3": 697.9479, "pridano_mimo_vystupek_a_konce_mm3": 0.0, "ubrano_mimo_vyrez_mm3": 0.0, "zmena_blize_nez_R126.4_mimo_konce_mm3": 0.0, "doplneny_konec_mimo_zamek: [nalezeno_mm3, ocekavano_mm3]": {"konec_s_vyrezem": [19.7871, 19.7873], "konec_s_vystupkem": [19.7871, 19.7873]}}, "oba_kryty_stejny_zamek": true, "konec_krytu_V002_prodlouzen_o_mm": 0.2, "drazka_prstence_C_konci_na_R_mm": 122.4, "prstenec_C_konci_na_R_mm": 122.0} |
| `zamek_podle_rozmeru` | PASS | {"hlava_mm": 8.0, "krcek_mm": 4.5, "zaobleni_krcku_u_hlavy_mm": 0.5, "zaobleni_krcku_u_krytu_mm": 1.0, "osa_zamku_R_mm": 131.2, "vule_dokola_mm": 0.1, "nabeh_zespodu_mm": [0.25, 0.4], "vystupek_zasahuje_za_osu_spary_mm": 9.5, "vystupek_vyska_z_mm": [-0.0, 12.9], "rez_v_okne_12_mm: [namereno_mm2, ocekavano_mm2]": {"nad_zakladnou_z8": {"konec_s_vystupkem_mm2": [202.4635, 202.4689], "konec_s_vyrezem_mm2": [82.9404, 82.9351]}, "nad_lemem_z2": {"konec_s_vystupkem_mm2": [126.9588, 126.9641], "konec_s_vyrezem_mm2": [44.4214, 44.4161]}}} |
| `ctyri_kryty_V002_bez_spary_do_sebe_zapadnou` | PASS | {"styky": {"90°": {"prekryv_mm3": 0.0, "mezera_mm": 0.0, "vule_vystupku_ve_vyrezu_mm": 0.1}, "180°": {"prekryv_mm3": 0.0, "mezera_mm": 0.0, "vule_vystupku_ve_vyrezu_mm": 0.1}, "270°": {"prekryv_mm3": 0.0, "mezera_mm": 0.0, "vule_vystupku_ve_vyrezu_mm": 0.1}, "0°": {"prekryv_mm3": 0.0, "mezera_mm": 0.0, "vule_vystupku_ve_vyrezu_mm": 0.1}}, "kryt_V002_vedle_krytu_V001_prekryv_mm3": 668.0432, "poznamka": "konce krytů V002 se dotýkají; rám je celý z krytů V001, nebo celý z krytů V002"} |
| `zamek_vule_do_vsech_smeru_mm` | PASS | {"podel_spary_ven_+x": 0.1002, "podel_spary_dovnitr_-x": 0.1002, "ke_krytu_s_klickou_+y": 0.0006, "od_krytu_s_klickou_-y": 0.1277, "vule_dokola_mm": 0.1, "kolik_v_otvoru_krytu_mm": 0.2} |
| `kryty_V002_nasazeni_shora_bez_kolize` | PASS | {"nejvetsi_prekryv_mm3": {"kryt_s_klickou_mezi_kryty_V002": 0.0, "kryt_V002_270": 0.0}, "kroku": 12} |
| `kryty_V002_okoli_beze_zmeny` | PASS | {"prekryv_se_zakladnami_srouby_a_maticemi_mm3": 0.0, "pohon: [mezera_kryt_V001_mm, mezera_kryt_V002_mm, prekryv_mm3]": {"desticka": [0.1, 0.1, 0.0], "mezikolo": [0.3, 0.3, 0.0], "terc_V001": [0.2828, 0.2828, 0.0], "kolik": [1.5, 1.5, 0.0], "terc_V002": [0.2828, 0.2828, 0.0], "ring_C": [0.35, 0.35, 0.0]}} |

### Tisknutelnost

| Kontrola | Stav | Hodnota / poznámka |
|---|---:|---|
| `ring_C_nove_mosty_jen_stropy_zubovych_mezer` | PASS | {"vyska_v_tisku_mm": 7.1, "novych_stropu": 198, "plocha_jednoho_mm2": 5.2362, "pribylo_mm2": 1028.4617, "ocekavano_mm2": 1036.7721, "rozpeti_mostu_mezi_zuby_mm": 2.9703, "radialni_hloubka_mezery_mm": 2.7, "ostatni_urovne_v001_v002_mm2": {"2.1": [373.9708, 373.9708], "3.5": [1263.0545, 1263.0545]}} |
| `kryt_s_klickou_zadne_nove_previsy` | PASS | {"v001_mm2": {"0.3": 38.4008, "2.9": 42.2119}, "v002_mm2": {"0.3": 38.4008, "2.9": 42.2119}} |
| `corner_cover_v002_zadne_nove_previsy` | PASS | {"corner_cover_v001_mm2": {"0.3": 38.4008, "2.9": 42.2119}, "corner_cover_v002_mm2": {"0.3": 38.4008, "2.9": 42.2119}} |
| `corner_cover_crank_v002_zadne_nove_previsy` | PASS | {"corner_cover_crank_v001_mm2": {"0.3": 38.4008, "2.9": 42.2119}, "corner_cover_crank_v002_mm2": {"0.3": 38.4008, "2.9": 42.2119}} |
| `previsy_crank_idler` | PASS | {"stropy_vyska_mm_plocha_mm2": {}, "poznamka": "bez převisů"} |
| `previsy_crank_pin` | PASS | {"stropy_vyska_mm_plocha_mm2": {}, "poznamka": "bez převisů"} |
| `previsy_crank_dial_v001` | PASS | {"stropy_vyska_mm_plocha_mm2": {"2.4": 21.2316}, "poznamka": "strop důlku pro kolík Ø5.2 mm"} |
| `previsy_crank_dial_v002` | PASS | {"stropy_vyska_mm_plocha_mm2": {"4.0": 544.3853}, "poznamka": "líc terče mezi žebry: 6 mostů od žebra k žebru, rozpětí do 13.5 mm"} |
| `previsy_crank_chassis` | PASS | {"stropy_vyska_mm_plocha_mm2": {"3.4": 27.8878}, "poznamka": "strop drážky pro kolík základny, most 4.6 mm"} |

### Soubory sestavy

| Kontrola | Stav | Hodnota / poznámka |
|---|---:|---|
| `STEP_sestavy` | PASS | {"teles": 43, "plastovych_dilu": 25, "referencnich_sroubu_a_matic": 18, "velikost_MB": 56.6253, "rozmery_mm": [280.0, 280.0, 26.8]} |
| `STL_sestavy_jen_referencni` | PASS | {"trojuhelniku": 248704, "rozmery_mm": [280.0, 280.0, 26.8], "poznamka": "netiskne se; tisknou se jen jednotlivé díly"} |

## Kontrolní součty exportů (SHA256)

| Soubor | Původ | SHA256 |
|---|---|---|
| `base_circle.step` | v001, beze změny | `aca43beed79ffb6fb2035cbdfccb6b16a029379c35348edf3bad2265b619a7c5` |
| `base_circle.stl` | v001, beze změny | `bfdceb9f017c0a65730d443f0d67b572ba5f5ac6625cc907f84780e061dd3323` |
| `base_square.step` | v001, beze změny | `64cd38a22ba84b70c492eda7de3095159daa0929e832b8cbf5d5f7cc973ce2ae` |
| `base_square.stl` | v001, beze změny | `65bb46f91205e315f7831b278ebd12a203de292f9549522d382c4eb16b33739c` |
| `center_retainer.step` | v001, beze změny | `b85be16557747ee3c61c6de3cc05a6ac550bd33889a5ada9fe7e74dec7e3b785` |
| `center_retainer.stl` | v001, beze změny | `2a02d9f31318801d7dae0c35b49a271018c00fca3ec1c22309f1522d0805da70` |
| `complete_assembly.step` | v002 | `2acca36763e3fce8d1e4fa95df6dad94d0f673023e762e9bb08581e248d1d3d5` |
| `complete_assembly_reference.stl` | v002 | `73521c93845275cee972fc3abad3af3b64d5fd064862efb162752b52fd7092a6` |
| `corner_cover_crank_v001.step` | v002 | `e052221a9f9d701e31be7b328e628d9c6f48011c6886dd9629fe354640f56c8f` |
| `corner_cover_crank_v001.stl` | v002 | `a789154ad24a02c1acabd543019f4a4bca3c8878602dba5b07f3a5cc38fca09d` |
| `corner_cover_crank_v002.step` | v002 | `286c922743d4dfb66382f7af396580146fd678bb4263acf90d4c2f0fe380748f` |
| `corner_cover_crank_v002.stl` | v002 | `ea8501c3ca0e0867e4268bb769c6bbd7878fdb6cf209ccb70122601c6f732569` |
| `corner_cover_v001.step` | v001 `corner_cover`, beze změny | `6e58ab3f58c9f31efeaad25d74ad645ec945a7b64049f30df6ab5f120b6fc84d` |
| `corner_cover_v001.stl` | v001 `corner_cover`, beze změny | `4ffb068ca0a593eb17a75a9fe04cb8caacf988faf05df6e86b288662cdb3f918` |
| `corner_cover_v002.step` | v002 | `50939e1629bd3e36b8e3bd26414a9c478a60f597f54cff3ed398b7ca173083fb` |
| `corner_cover_v002.stl` | v002 | `c338871cca9953afde93aa09128fa6f71ec7d4edfb2e9e6b4c925ea96faf8c5e` |
| `crank_chassis.step` | v002 | `155b57ddd25525cde2342ddcdeb7d10cfba6dd17189674ff8e191fc490d489b9` |
| `crank_chassis.stl` | v002 | `f7343c29a3f68e1fd8063b663319460970e4ef9322b309727491868e554e03bf` |
| `crank_dial_v001.step` | v002 | `2a80ddf64f82944775195f1db9c38b923e861b13ee4925745ded512059eb8461` |
| `crank_dial_v001.stl` | v002 | `9133fcbd204f0d39dbe3d7e4dbe5c28d65d7a9b002e9a3515200af7e5033c092` |
| `crank_dial_v002.step` | v002 | `374888d01665cc3f76ca6c5d37f33d6f959c090d4525a92286c6ef736c5ea5df` |
| `crank_dial_v002.stl` | v002 | `ea290f72cd6a44cdfece509517c8c55de5ffb7d8cedc2594e7a85584331440eb` |
| `crank_idler.step` | v002 | `425c399f2350d8eedde6201a5b739d7797e3643ade36e88d4472312e1ed8b2d5` |
| `crank_idler.stl` | v002 | `df98f89dc55da348a166122078de62a554a7c3c33c8ccaa9c2b9293c0fa778da` |
| `crank_pin.step` | v002 | `9b9630e23de60ce3495ab617df34f33ec27a3729a97d53050e1ab56efc92ceb6` |
| `crank_pin.stl` | v002 | `05203726d882f88c5713db707847262b665e2dd0bdc3d272fd555a001399a691` |
| `idler_large.step` | v001, beze změny | `3dd385a45508b6c305075fb280961594f5699160b1042be01a1775f1a6797f7b` |
| `idler_large.stl` | v001, beze změny | `4477d72cb070fd2ef4757581aed5d39a299a0ad1d3ebb626b26f8340c7d98c6a` |
| `idler_small.step` | v001, beze změny | `05b0a3d59aa49a6dd53d12b4a844f4189aa825a40256180cad7d2c48a48bf2e6` |
| `idler_small.stl` | v001, beze změny | `788ae24a898f007c169774cd5e06d085f668d9ced0489619f3a41861fb1eb4b3` |
| `ring_A.step` | v001, beze změny | `78b54600ea542944b7a4a61a9386c5dc47c97c1ae74f496db50a78f7cdee5822` |
| `ring_A.stl` | v001, beze změny | `6b2f63a82041497f6ebf995b5fa0cad47d72b1d4b6bc7cd2e6c8842dda70cc94` |
| `ring_B.step` | v001, beze změny | `dcad326911bb38eef4e7e18d46704b9be1c791004adbdb8298f0779d66d62347` |
| `ring_B.stl` | v001, beze změny | `84fef5f62264c4bedf320ace2be85c0fea5a666188597e265f21621d882ef5bc` |
| `ring_C.step` | v002 | `5965b334be04b346a7be38d5e01eebb54b03154d96e35af8b5b3dbca8f04af9c` |
| `ring_C.stl` | v002 | `2409290d1e37996f002c3c2c94599c133ce2df6c7765a17c819e550fe0c789d1` |
| `ring_C_test_segment.step` | v002 | `459e069da5c4c4f40ca5c78c4c033c23b45b67242baed1c822c685e2d2efa25d` |
| `ring_C_test_segment.stl` | v002 | `3a0441926d2a3eb6edad54267f657463a1991e99fabfe1f0612c8d2e096753b5` |

## Hranice ověření

Kontroly používají nominální geometrii. Nenahrazují zkušební tisk, prohlídku řezů ve sliceru ani zkoušku chodu: neověřují tření, potřebný moment na kličce, skutečnou vůli vytištěných zubů ani kvalitu mostů nad zubovými mezerami kruhu C a mostů líce mezi žebry terče V002, ani skutečnou vůli vytištěných zámků krytů V002.
