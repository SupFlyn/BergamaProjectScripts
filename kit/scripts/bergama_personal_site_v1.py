# -*- coding: utf-8 -*-
"""bergama_personal_site_v1.py (2 Jan 2027): the surroundings of the three buildings out of the masterplan SVG, for "space interaction" (bergama_personal_sheet_diagrams_v1.py --site).
  python bergama_personal_site_v1.py MASTERPLAN.svg site.pkl        works when it ends with "ok" """
import sys,pickle,time
SVG,OUT=sys.argv[1:3]; sys.argv=sys.argv[:1]
import bergama_section_zones_v1 as Z
from lxml import etree
from shapely.geometry import box
t=time.time()
root=etree.parse(SVG,etree.XMLParser(huge_tree=True)).getroot(); print("parsed",time.time()-t,flush=True)
W={"hub":(215,330,860,735),"begum":(3370,760,4040,1095),"n6":(4390,370,5030,765)}
L=["su_outline","hardscape_general_circulation","bisiklet_yolu","kanopi","teras","iskele_kenari","sera","merdiven","merdivem","basamak","begum_su_merdiven","sport_courts","oyun_ve_spor_alani","araba_yolu","sitting","pazar","evler","existing_buildings","seed_exchangne","sx-timber-deck","workshop_alan","tarihi","Historical_exhibiton","teras_vektor","teras-2","teras_2","_proposed_buildings","craft_quarter_walls"]
out={k:{} for k in W}
for l in L+["lawn"]:
    try: q=Z.lawns(root) if l=="lawn" else Z.shapes(root,l,1.5,None)
    except Exception as e: print("ERR",l,e); continue
    for k,w in W.items():
        b=box(*w); out[k][l]=[g.intersection(b).simplify(.15) for g in q if g.intersects(b)]
    print(l,len(q),{k:len(out[k][l]) for k in W},flush=True)
a,k_,o=Z.crowns_of(root)
for k,w in W.items():
    i=[int((w[0]-o[0])/k_),int((w[1]-o[1])/k_),int((w[2]-o[0])/k_),int((w[3]-o[1])/k_)]
    out[k]["crowns"]=(a[max(i[1],0):i[3],max(i[0],0):i[2]],k_,(o[0]+max(i[0],0)*k_,o[1]+max(i[1],0)*k_)); out[k]["win"]=w
pickle.dump(out,open(OUT,"wb")); print("ok",time.time()-t)
