# -*- coding: utf-8 -*-
"""Bergama: writes the job files of the finals (f_*) and of their 960 px previews (p_*) and 480 px site tests (q_*) from the frozen test jobs, and the queue list.  v13, 25 Dec 2026 (v13: masterplan_v13, n5 from the quay at 67, -71 where 75 % of the building is free; v12: tree models v3, every second tree mirrored, other clothes for repeated figures; v11: real tree species in all views; mirror dots of 0.4 mm in all N6 glass, 0.2 mm stopped the graphics driver three times; the hooded man is out; v8: one_jacket_v2; v7: masterplan_v12, crowd without rb_stand_f02; no job may name that figure; v6: finer mirror dots in the N6 panes; v5: grain along the rails of N6, lighter jacket in n7; v4: n4 only view A9, final_extras_v2; v3: the last changes of h1, h2, h3, n5, n9, n10; v2: q_*).  Starts nothing.
When river8 is converted: RIVER = 8, run again, render the previews first, then the finals (only after the go).
Tiles: a tile with its overlap has about the size of the test picture, so the graphics memory stays at the level of the test. 4k scans only where the test leaves 892 MiB more (measured: h1 960 px 6810 MiB, h1 4095 x 1969 in 3 x 3 tiles with 4k scans 7702 MiB)."""
import os,re,csv,math,glob
RIVER=7
H=os.path.dirname(os.path.abspath(__file__)); J=os.path.join(H,"jobs"); O=os.path.join(os.path.dirname(H), *(("Assets",) if os.path.isdir(os.path.join(os.path.dirname(H), "Assets", "output", "bergama_ue5")) else ()), "output", "bergama_ue5","nil")
HUB,BEG,N6=(2277,1205),(2277,1181),(2277,1070)
P=[("h1","h1_r2_hub_stream",(4095,1969)),("h2","h2_r3_hub_west",HUB),("h3","h3_r5_hub_entrance",HUB),("n3","n3_r13_hub_hall",HUB),("n12","n12_r5_hub_reading_room",HUB),
   ("n4","n4_r6_panel",(3115,1788)),("n5","n5_r4_begum_river",(4095,1969)),("n1","n1_r4_begum_hall_dusk",BEG),("n2","n2_begum_court",BEG),
   ("n9","n9_r3_n6_title",(4095,1247)),("n7","n7_r2_n6_open_way",N6),("n8","n8_r4_n6_cafe",N6),("n8b","n8b_r4_n6_library",N6),("n10","n10_r4_n6_lab",N6),("n11","n11_r3_n6_park_side",(2960,643))]
X=lambda k:'FINAL = "%s"\nR6_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_final_extras_v2.py")\nexec(compile(open(R6_, encoding="utf-8-sig").read(), R6_, "exec"), globals())\n'%k
GL='R5_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_hub_glass_v2.py")\nexec(compile(open(R5_, encoding="utf-8-sig").read(), R5_, "exec"), globals())\n'
PRE={ # settings put in just before the start of the picture
 "h1":GL+'LIGHT_CLOTHES = ()\nTINT_CLOTHES = {"rb_walk_f02": ("red", 0.423), "rb_walk_f01": ("red", 1.808), "rb_walk_m04": ("navy", 2.355)}      # people on the ramp; rb_walk_m01 wears dark red of its own\n',
 "h2":GL+X("h2"),
 "n5":'CAMS["begum_paved"]["T2"].update({"pos": (67.0, -71.0), "eye": 1.6, "to": (54.4, -22.2), "lens": 31.0, "shift": -0.05})      # camera_free_v1.py: 75 % of the building free (before: 47 %)\nMAT["plaster"] = (MAT["plaster"][0], "".join("%02X" % round(int(MAT["plaster"][1][i:i + 2], 16) * 0.93) for i in (0, 2, 4))) + tuple(MAT["plaster"][2:])      # white plaster in the sun a little lower\n',
 "n9":'CAMS["n6v122"]["C9"]["room"] = 2.9      # rooms glow a little more\n'+X("n9"),
 "n10":'MAT["lawn"] = (MAT["lawn"][0], "".join("%02X" % int(int(MAT["lawn"][1][i:i + 2], 16) * 0.86) for i in (0, 2, 4))) + tuple(MAT["lawn"][2:])      # lawn outside one step darker\n',
 "n4":'VIEW.pop("B9", None)      # the site picture renders every view in the list\n',
 "n11":'CAMS["n6v122"]["C11"]["ev"] = {"blue": -1.6}      # one step brighter\n'}
TA='R7_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_timber_along_v1.py")\nexec(compile(open(R7_, encoding="utf-8-sig").read(), R7_, "exec"), globals())\n'
for k_ in ("n7","n8","n8b","n9","n10","n11"): PRE[k_]=PRE.get(k_,"")+TA
FP='DOTS = 25\nR9_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_fine_pane_v2.py")\nexec(compile(open(R9_, encoding="utf-8-sig").read(), R9_, "exec"), globals())\n'
for k_ in ("n7","n8","n8b","n9","n10","n11"): PRE[k_]+=FP
FOLK={"n7":"C7f","h2":"W1f","h3":"A2f","n5":"T2f","n10":"I10f"}      # people lists of the finals
OUTSIDE=("h1","h2","h3","n4","n5","n2","n9","n7","n11")      # q_* = 480 px after a new site file, without the changes of the finals, to compare with the river7 pictures
OPEN={}
def one(s,a,b,what):
    assert s.count(a)==1,(what,a,s.count(a)); return s.replace(a,b)
Q=[]
for k,src,(W,Hh) in P:
    t=open(os.path.join(J,src+".py"),encoding="utf-8-sig").read()
    m=re.search(r'px=(\d+), py=(\d+), spp=(\d+)',t); w0,h0,spp=map(int,m.groups())
    if k=="n5": h0f=462
    else: h0f=round(960*Hh/W)
    if k=="n4":
        t=one(t,'views=["A9", "B9"]','views=["A9"]',k)
        t=one(t,'T_.replace(K_, "pass")','T_.replace(K_, "pass").replace("TOWN = 0.88", "TOWN = 1.056")',k)      # town grey 125 -> about 150 of 255
        t=t.replace('"siteair7"','"siteair%d"'%RIVER)
    E_='exec(compile(TXT, SRC, "exec"), globals())\n'; t=one(t,E_,E_+'RT_ = os.path.join(ROOT0, "ue5_render_nil", "bergama_ue5_real_trees_in_views_v2.py")\nexec(compile(open(RT_, encoding="utf-8-sig").read(), RT_, "exec"), globals())\n',k)      # before the view scripts
    if k=="n12": t=one(t,"rnd.uniform(650, 1000) / max(b.max.z - b.min.z, 1.0), -20.0","real_scale(m, rnd, dist(p)), -8.0",k)
    if k!="n4": t=one(t,"\nCFG.update(only=","\nRL_ = os.path.join(ROOT0, \"ue5_render_nil\", \"bergama_ue5_figure_looks_v1.py\")\nexec(compile(open(RL_, encoding=\"utf-8-sig\").read(), RL_, \"exec\"), globals())\nCFG.update(only=",k)
    t=t.replace("bergama_ue5_masterplan_v11.py","bergama_ue5_masterplan_v13.py")
    if k=="n3": t=t.replace('views=["I6", "P1"]','views=["I6"]')
    if k=="h1": t=one(t,"bergama_ue5_hub_outside_v2.py","bergama_ue5_hub_outside_v4.py",k)      # as in the size check t1_h1_tiles
    t=re.sub(r"bergama_ue5_finer_v[23]","bergama_ue5_finer_v4",t).replace("bergama_ue5_river_view_v4.py","bergama_ue5_river_view_v5.py")
    if k in ("h1","h2","h3"): t=t.replace("bergama_ue5_site_objects_look_v2.py","bergama_ue5_site_objects_look_v3.py").replace("bergama_ue5_hub_glass_v1.py","bergama_ue5_hub_glass_v2.py")
    if k in FOLK: t=re.sub(r'people_of="[^"]+"','people_of="%s"'%FOLK[k],t) if "people_of=" in t else one(t,"people=True,",'people=True, people_of="%s",'%FOLK[k],k)
    t=t.replace('HUB_VIEWS = (','HUB_SITE = "hub_river%d"\nHUB_VIEWS = ('%RIVER)
    run=open(os.path.join(O,src+".run.txt"),encoding="utf-8-sig",errors="replace").read()
    e=re.findall(r"end after ([\d.]+) min; Unreal memory peak ([\d.]+) GB, of it in real memory ([\d.]+) GB; graphics peak (\d+) MiB",run)[-1]; g=int(e[3])
    lg=open(os.path.join(O,re.search(r'"nil", "([^"]+)"',t).group(1),"log.txt"),encoding="utf-8-sig",errors="replace").read()
    setup=int(re.findall(r"(\d+) s to set up",lg)[-1])/60; ren=float(re.findall(r"done \([^)]*\): ([\d.]+) min",lg)[-1])-setup
    nv=len(re.findall(r"^render ",lg,re.M)) or 1; ren/=nv
    n=max(1,round(W*1.2/960)); fourk=g+892<=7750; est=g+892 if fourk else g
    tw,th=W/n*1.2,Hh/n*1.2; mins=ren*(W*Hh*1.44)/(w0*h0)+setup+1
    river='for k_ in list(globals().get("SITE_OF", {})):\n    SITE_OF[k_] = str(SITE_OF[k_]).replace("river7", "river%d")\n'%RIVER
    pre=river+PRE.get(k,"")
    f=pre+("" if fourk else "HERO_4K = ()      # 2k scans as in the test: graphics memory\n")
    out=re.search(r'"nil", "([^"]+)"',t).group(0)
    for kind,px,py,add,body in (("f",W,Hh,", tiles=%d, overlap=0.1"%n,f),("p",960,h0f,"",pre))+((("q",480,round(480*Hh/W),"",river),) if k in OUTSIDE else ()):
        assert "rb_stand_f02" not in t and "rb_walk_m03" not in t+f,k
        s=one(t,m.group(0),"px=%d, py=%d, spp=512%s"%(px,py,add),k); s=one(s,out,'"nil", "%s_%s"'%(kind,k),k); i=s.index("CFG.update(only="); s=s[:i]+body+s[i:]
        compile(s,k,"exec"); open(os.path.join(J,"%s_%s.py"%(kind,k)),"w",encoding="utf-8",newline="\n").write(s)
    Q.append(["f_"+k,src,"%d x %d"%(W,Hh),512,"%d x %d"%(n,n),"%d x %d"%(round(tw),round(th)),"4k" if fourk else "2k",g,est,round(float(e[1])+3.1,1),e[2],round(mins),OPEN.get(k,"-")])
with open(os.path.join(H,"FINALS_QUEUE.csv"),"w",encoding="utf-8-sig",newline="") as fo:
    c=csv.writer(fo); c.writerow(["job","from test","size px","samples","tiles","tile with overlap px","large scans","graphics peak test MiB","graphics peak estimate MiB (card 8188)","Unreal memory estimate GB","real memory test GB","minutes, upper estimate","still open"]); c.writerows(Q)
for q in Q: print(" | ".join(map(str,q)))
print("sum minutes",sum(q[11] for q in Q))