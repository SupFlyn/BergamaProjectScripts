# Handover: Archicad site model (AcBuild v2.18aa to v2.18ag), 2 Dec 2026

This note hands over from the Archicad thread "Perfect the Archicad model v2.18" (30 Nov 21:00 UTC to 2 Dec 06:30 UTC) to the next Archicad thread. Aras asked for it on 2 Dec 06:28 UTC: "resolve this thread write a proper in depth handover note", "do the library work indexing and pointing and such", "after that run the latest file on laptop and resolve this thread".

**Conventions:**
- Times are UTC; Aras is in Istanbul (UTC+3).
- Coordinates like 29933.7,32276.5 are survey metres.
- Every number comes from a build log, a laptop/Desktop QA dump or the code, unless marked ASSUMED or NOT KNOWN.

---

## 1. Read first

| Need | Read first | Full source |
|---|---|---|
| Current script | this note, section 3 | -> GitHub main kit/scripts/bergama_acbuild_v2_18ag.py (main 868df5f, PR #843), line 40 VERSION lists every change, newest first |
| Every fault Aras raised + fix history | kit/notes/archicad_feedback_tracker.md, section "1 Dec 2026 v2.18 QA -> v2.18aa" + "2 Dec" | -> same file |
| The model before this thread | library/_index/knowhow/archicad_handover_2026-12-01.md | -> sections 2-12 there |
| Canopy rules | kit/notes/canopy_rules_2026-11-30.md (CAN_STEP row added) | -> same |
| Launcher | kit/scripts/bergama_build_next_v9.py (main, PR #834) | -> same |
| Masterplan reader / tracer | kit/scripts/bergama_masterplanbase_v1_12.py, bergama_picturetrace_v1_2.py | -> same; inputs in section 5 |
| Cause trace of open faults 2, 4, 6, 7, 9 (review thread, 2 Dec) | /mnt/project-files/archicad/trace_causes_2026-12-02.md | -> laptop logs\trace_2026-12-02\ |
| Why the night of 1-2 Dec was lost | section 6 | -> memory reference-archicad-gsid-login-2026-12-02 |
| Aras's rules from this thread | section 7 | -> memory feedback-proposal-only-builds-2026-12-01, feedback-fix-everything-v219-2026-12-01, feedback-overnight-dec1-2026-12-01 |

## 2. Where the model is

**LAPTOP KernelOS-PC** (RC env_01PvF3PMBgRsFy6fEKYhEiGx), `Downloads\Bergama\Project Files\archicad\`. NEWEST BUILT + CHECKED SET:
- `Bergama_AC_v2.18af_proposal.pln`: 34,727 elements (1 Dec 04:13 UTC).
- `Bergama_AC_v2.18af_context.pln`: 43,662 elements (04:14 UTC).
- `Bergama_AC_v2.18af.pln` (master): 78,539 elements, rebuilt 1 Dec ~06:55 UTC. Hotlinks point at the af files; 3D opens in 52 s.
- QA page: https://claude.ai/artifact/7fv1VmN9XHQhAjUiSraaWs
- QA files: logs\qa_v2_18af_2026-12-01.txt, qa_quay_v2_18af, slot5936_v2_18af; output\qa_v2_18af_2026-12-01.zip.
- `archicad\_partial_2026-12-01\Bergama_AC_v2.18af.pln` = Aras's own save at 04:39 UTC. It still links the v2.18ae files (the laptop restarted at 06:14 UTC before the relink step). Kept untouched; `_partial_2026-12-01\rebuild\` holds a half-built master.
- Older sets v2.18, v2.18aa to v2.18ae are on the laptop too.
- QA/trace tools (laptop only, NOT on main): scripts\_qa\trace_slot5936_v2_18ae.py, trace_v2_18af_job88.py, plus the QA dump scripts.

**DESKTOP** (RC env_01HweQvdNhiue1RQVM2g3YoH; 23 GB RAM; Archicad 30 R1 INT 3001 + Tapir 2.0.0; py 3.13.16 + shapely 2.2.0; no git; raw GitHub reachable):
- Newest built set: v2.16ay (29 Nov 13:32-13:51). Nothing from v2.17 or later was built there.
- `Bergama_AC_v2.18ag_proposal.pln` = an UNBUILT copy of v2.16ay (169.6 MB). Not a model.
- 25 more unbuilt copies (~4 GB) in `archicad\_failed_start_*`. Can be removed when Aras says so.
- Caches REBUILT 1 Dec ~21:30 local on the B19 masterplan: MasterplanBase v1.12 (104 green rings, 7,052 plants, 10 iskeletas rings replace 31 B19 pieces, building check 98 %, masterplan.json 31.6 MB) and PictureTrace v1.2 (1,388 pieces from 76 pictures). Old caches copied to `cached\_before_b19_2026-12-01\`.
- One gap: pictures_keep.json has 0 layers, because the Desktop's old pictures.json had no agaclar-2 key. Compare tree counts with the laptop when the Desktop first builds.
- Scripts placed: bergama_acbuild_v2_18ag.py (sha checked), masterplanbase v1.12, picturetrace v1.2, `bergama_build_next_v9_main.py` (= main's v9; the local v9 is older), `scripts\_qa\bga_qa_v1.py` (read-only QA tool, never run; NOT on main).
- Closed on Aras's word 2 Dec 06:27 UTC ("close everything on desktop").

## 3. Script versions (main; 8 kept: v2_18, v2_18aa to v2_18ag)

| Version | PR / main | What changed | Built? Result |
|---|---|---|---|
| v2.18aa | #837, b99a27e | RB_QUAY stone quay + 1.10 m parapet where the 1 : 3 bank doesn't fit; CAN_STEP canopies in 1.5 m ground bands; canopy column in the river on SEAT_GZ; balconies `_wh`; ground FLAG tile places | laptop, master 78,442 el; sand teeth up the quay faces |
| v2.18ab | #838, 4fb6076 | `_quay_dense` outline points at the quay foot; wall top on the built ground; CAN_LIFT_CLR_MAX 6 m | 78,467 el; teeth mostly gone; canopy 29990,32254 median 8.72 m |
| v2.18ac | #839, 41ab05f | quay marking beside the terraces too | 78,479 el; 1 m slot at 5936 |
| v2.18ad | #840, 33e41e7 | quay piece left out only if its middle is inside a terrace | 78,498 el; slot stayed; 6 walls along terrace edges, 4 over the bed |
| v2.18ae | #841, 27cb828 | quay line cut exactly at terraces; runs within 1 m along a terrace edge for > 2 m left out; foot down to the reed-dug bed | 78,503 el; west walls gone, 0 floating; slot stayed |
| v2.18af | #842, 7476f59 | `cut_terr` on his istinaat (bank wall) lines too; quay cut square beside built bank walls; SHORE_FLUSH matched by middle | 78,539 el; slot narrower (1 m grass strip left); gap B closed, A partly; 35 end gaps (was 19); 3 low tops |
| v2.18ag | #843, 868df5f | Aras's card 1 Dec 07:19 "Stone quay wall under the stairs": a terrace whose lowest level stands > 0.6 m over the bed stands on the quay wall (top = its lowest level; parapet only where his rows don't go on in front); bank wall top follows the BUILT ground (cover); `BERGAMA_LINKS_ONLY=1` master relink-only mode; "python step (v2.18ag timing)" marks in the progress file | BUILT 2 Dec 06:45 UTC on the laptop, PROPOSAL ONLY: Bergama_AC_v2.18ag_proposal.pln 34,728 el; 51 quay walls; "1 terrace(s) over the bed stand on the quay (8 piece(s))"; same 4 FLAGs as af; build 847 s (af 1,000 s); logs\job93_build_v2_18ag_20261202_0930.txt. Not yet reviewed |

v2.18ag file: 1,321,587 B, sha256 de40e94456b842fa728223cb8d734271a66b8a22e803bcfcc5043470f7dadfa8.

**Next free script slot:** git mv the oldest (bergama_acbuild_v2_18.py) to the new name, then copy v2_18ag over it.

**Next name:** v2.18ah for own edits; a number (v2.19) only when Aras reviews the 3D with attachments (his 30 Nov 22:18 rule).

## 4. Open faults (v2.18af QA + traces; v2.18ag not yet checked)

| # | Fault | Measured cause | State |
|---|---|---|---|
| 1 | 5936 water stairs: grass face / slot between bank wall and stair block | JOB 88 (logs\cause_v2_18af_2026-12-01.txt): street ~73.4, bed 65.6; his ring (begum_su_merdiven outline-2 'r' #12, 104 m2) holds rows on only 33 m2 at 70.65-72.00; the terrain under them is cut by the bed SEO | v2.18ag rule (quay under terraces over the bed), unchecked |
| 2 | 35 wall-end gaps 0.05-3 m (v2.18ae 19) | 17 at bank-wall square ends (0.08-0.72 m, e.g. 30347.7,31719.2), 4 at terrace cuts (2.59 m at 30771.2,31158.1), 4 elsewhere | open; cause per gap not traced |
| 3 | walls whose top ends under the ground behind: 4c16442a9ac4014b (29636.8,32719.8, 2.11 m low), 26cad1a847c31584 (30771.2,31158.3, 1.12 m low) | survey vs built ground (cover) behind; ASSUMED cause | v2.18ag bank-top rule, unchecked |
| 4 | 1 wall 0.19 m over the bed: f8b225c656d76c8e at 29911.9,32279.3 | NOT KNOWN | open |
| 5 | High canopy 29990,32254: underside median 8.72 m | 8° roof over a 5.6 m ground fall; inherent to the modular grid | reported |
| 6 | 6 raised greens 1.4-2.9 m with no stair (29953-30004, 32246-32291) | NOT traced | open |
| 7 | 13 "pixel stair" corners on green/paving edges | NOT traced in this thread | open |
| 8 | 22 of 51 market stalls sunk | his 27 Nov "Keep all, set into the ground" | his choice |
| 9 | Amphitheatre stage block 3.54 m above the lawn; ramp wedge wall | NOT traced | open |
| 10 | Wet river winter 73.8 % / summer 26.1 %; mid-river bumps 1,768 m2 | bumps = canal bank slopes beside an off-centre centreline (30 Nov JOB 77/78) | open |
| 11 | Survey street left (19 m2); T8 dip 3.6 m at 30407.7,31610.0 (his water paint) | - | open / his paint |

Unchanged and fine through af: no Y column forking under 2.30 m; both bridge ends.

## 5. Inputs the model reads (both PCs need the same)

- `Data\assets\plan\B19_setB_layers100.svg` (247,227,993 B, MD5 00DB2AEC77DAE1FC7B6FA5806A2D83BF)
- `Data\assets\plan\greenary_2026-11-30.svg` (15,327,894 B, md5 2b3834f8...; also GitHub kit/Data/ and project uploads d5d1699b...)
- `Data\assets\plan\iskeletas_rings_2026-11-30.json` (GitHub kit/Data/)
- `masterplan_Latest.svg`, kept for the KEEP layers (trees, stones).
- Caches: cached\bergama_masterplanbase\masterplan.json + pictures.json (B19). Sections, mapbase and survey caches are from 15-16 Nov on both PCs.
- Run order after a masterplan change: masterplanbase v1.12, then picturetrace v1.2, then AcBuild.

## 6. What went wrong (do not repeat)

1. **The slot took five versions (ac to ag).** I re-tuned the quay-wall rule four times before measuring. The JOB 86/88 traces showed the real causes: a bank wall dropped whole within 1 m of the terrace, and the stairs being too shallow to reach the bed. Rule: trace first (his 25 Nov "change approach on repeats").
2. **Every build rebuilt all three files (~45-50 min).** The fixes were proposal-only, and the master rebuilt only to relink. Aras 1 Dec 07:20-07:21 UTC: "Why rebuild ? Just check and build on top". JOB 89: a proposal run is 996 s, of which 916 s is the script's own Python (459 s of site generation before the first element call, 147 s reading caches). Only ~5 s goes to writing elements (34,477 kept, 251 made). The master run is 1,379 s, of which ChangeHotlinkNodes takes 286 s.
3. **The night of 1-2 Dec was lost.** Every Archicad start on the Desktop stopped at the "Start Archicad 30" Starter. 26 retries ran from 22:10 to 07:22 local. The cause, found only at 07:50 local, is in the Starter log: "GSID::MandatoryLoginManager::SetState: Mandatory GSID login state change: 0 -> 3", and GSID\Configs\Archicad 30 INT\config.dat was rewritten at the first failed start. The Graphisoft ID sign-in had ended, and only Aras can sign in. Rule: read the Starter/GSID log at the first failure, tell Aras at once, never loop retries; meanwhile do script work. Aras: "damn it you are so stupid".
4. The laptop restarted at 06:14 UTC on 1 Dec, mid master build.

## 7. Aras's instructions this thread (verbatim, UTC)

- 30 Nov 21:54 "Fix everything without waiting on my input".
- 30 Nov 22:18 "go with aa naming when i am not reviewing 3D not sending attachments with my feedback".
- 1 Dec 07:16 (via coordinator) "Please offload the work when you can to the desktop".
- 1 Dec 07:19 card: "Stone quay wall under the stairs".
- 1 Dec 07:20 "Why you edit master and context file when you dont need to like edits we talked about is just about proposal file"; 07:21 "Why rebuild ? Just check and build on top like if the changes are small builds should be shorter".
- 1 Dec 18:33 "Work on desktop", "Work and fix everything"; 18:36 "Fix everything you can troughout the night around 9.10am make sure you are finished"; 18:37 "Dont wait any input on my continue with defaults over and over".
- 2 Dec 06:27 "close everything on desktop"; 06:28 handover + library work; "after that run the latest file on laptop and resolve this thread".

## 8. Next steps for the next Archicad thread

1. **(DONE 2 Dec 06:45 UTC, JOB 93)** Build v2.18ag, proposal only, from the v2.18af proposal on the laptop:
   `py -3 scripts\bergama_build_next_v9.py build --only proposal --acbuild bergama_acbuild_v2_18ag.py`
   Sync the launcher to main's v9 first if the laptop copy is older. Then QA the 5936 stairs (box 29925-29950, 32265-32290), the two low-top walls and the end gaps.
2. **If he needs the joined file:** copy the af master, then run `set BERGAMA_LINKS_ONLY=1` + `--only master`. That only relinks (~5-8 min).
3. **Speed:** read the "python step (v2.18ag timing)" lines in the progress file, then cache the heaviest steps by an input fingerprint (output must not change; his 15 Nov SPEEDUPS rule).
4. **Put the QA tools on main:** Desktop scripts\_qa\bga_qa_v1.py and the laptop traces.
5. **Open faults** 2, 4, 6, 7, 9 (section 4): trace each cause first, then one batch version.

## 9. Context the next step must not miss

- Newest BUILT: laptop Bergama_AC_v2.18ag_proposal.pln (2 Dec 06:45 UTC, proposal only; context + master are still v2.18af). Newest CHECKED: v2.18af. The review thread "Review the latest Archicad model" reviews ag.
- The Desktop needs Aras's Graphisoft ID sign-in before any Archicad run; the laptop was signed in on 1 Dec.
- One Archicad at a time (shared licence), Desktop first when it works, laptop otherwise.
- Never delete on his PCs: move aside. His _archive folders are never touched.
- Push every script change to main and merge it yourself; keep 8 AcBuild versions.
- The 5936 stairs decision is his (card 1 Dec 07:19). Don't re-open it.
