# masterplan_Latest.svg: layers and what AcBuild builds from each (28 Nov 2026)

Replaces, for the model, the "Next masterplan revision" plan (24 Nov) and the old masterplan.svg layer list in `archicad_acbuild.md`: that revision ARRIVED as masterplan_Latest.svg and is the source of every build since v2.11.

| Need | Read first | Full source |
|---|---|---|
| which SVG the model reads | this note, row "Source" | MasterplanBase v1.10 line 30 (`VERSION`) -> `kit/scripts/bergama_masterplanbase_v1_10.py` |
| new layer name -> key AcBuild reads | table below | `KEY_ALIAS`, `KEY_CUT` -> `kit/scripts/bergama_masterplanbase_v1_10.py` lines 58-76 |
| what is built from a key | table below | `_audit_status`, `COVER_LAYERS`, `COVER_SOLID`, `MP_SLABS`, `MP_UNSURE` -> `kit/scripts/bergama_acbuild_v2_16am.py` |

**Source.** Aras 24 Nov 22:20 UTC: "latest svg is here C:\Users\Administrator\Downloads\masterplan_Latest.svg please do whatever you need to do". Copy at `Data\assets\plan\masterplan_Latest.svg` (461 MB, 25 Nov 01:22; build history `archicad_build_history_2026-11.md` line 33). MasterplanBase v1.10 reads it into `cached\bergama_masterplanbase\masterplan.json`. NOT in the cloud: `/mnt/project-files/masterplan.svg`, `masterplan2.svg` and `master.svg` are the older 15 Nov files.

**No assets layer** in this file (no people / cars from it). His 24 Nov plan (assets/trees, assets/people, three terrace sublayers) is NOT how this file is organised: read the table, not that plan.

| His layer (new file) | Key AcBuild reads | Built as (v2.16am) |
|---|---|---|
| yesil_alan/kesin_yesil_alan, belki_yesil_alan, begum_yesil_alan, yesil_alanlar, yesil_alan_duzeltmeleri, yol_kenari_yesil_alan_eklemeleri | master/kesin_yesil, master/belki_yesil, master/begum_yesil, master | green cover (park) |
| yesil_alan/yesil_alanlar/path | master/Layer_49 | park path cover |
| yesil_alan/ekstra_greenary_alanlar | doldrurma | green cover |
| _hardscape/hardscape_general_circulation | yuruyus/circulation | paving cover |
| _hardscape/bina_etrafi | yuruyus/bina_cerceve | paving cover (v2.16am; was its own 15 cm slab) |
| _hardscape/iskele_kenari | yuruyus/iskele_kenari | grey quay paving |
| ev-yol/araba_yolu | araba_yolu | road cover |
| ev-yol/existing_roads, existing_buildings, evler | ev-yol/aras/..., builts2 | not from the SVG: survey (MapBase) |
| tarihi/heritage, tarihi/kizil_avlu | heritage, kizil_avlu | survey footprints (historic red); Kızıl Avlu walls |
| _proposed_buildings | desings | node buildings |
| kanopi | teras_-_canopy/kanopi | canopies |
| teras | teras_-_canopy/teras | timber ground cover following the real soil, 5 cm over it (v2.16am, Aras 28 Nov 16:41 UTC); was one level slab |
| teras/egim_yonu | egim_yonu | not read, on purpose: Aras 28 Nov 16:41 UTC "Egim yonu i dont think that you need to draw even you can ignore it and apply accordingly to the real soil height" |
| bisiklet_yolu | bisiklet | cycle path cover |
| kopruler/path-2 | kopruler/path | bridges |
| su/sazlik | sazlik | reed bed |
| alanlar/* | alanlar | his symbols: real-size objects, decks, beds, courts, seating (v2.16af) |
| agaclar (PLANTING_v13_1 inside it) | agaclar-2 | trees by species (`TREE_SP`) |
| agaclar/diger_agaclar (186k pieces) | agaclar-2/diger_agaclar | NOT built. Open, v2.16am part 2 |
| agaclar/tas-2 | agaclar-2/tas-2 | boulders (0.3 m2 and more) |

**Still a guess ("BGA ? unsure" layer):** only `yeni` (new surface 10 cm). v2.16am (PR #777) took araba_yolu, circulation, bina_cerceve, kesin_yesil and begum_yesil off the unsure list, because the new names say what they are.

**Open (needs a Desktop look at masterplan.json first):** how diger_agaclar draws a tree (picture box, vector group?), then one tree object per drawn tree.
