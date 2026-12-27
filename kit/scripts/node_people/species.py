import csv,json,sys,math
D=sys.argv[1]; S=json.load(open(D+'/scene.json')); cx,cy=S['centre_survey']; a=math.radians(S['direction_land_to_water_deg']); c,s=math.cos(a),math.sin(a); o=[]
for r in csv.DictReader(open('/mnt/project-files/ue5_renders_2026-12-24/TREES_BY_SPECIES_v38_survey.csv')):
    x,y=float(r['E'])-cx,float(r['N'])-cy; u,v=x*c+y*s,-x*s+y*c
    if max(abs(u),abs(v))<S['size_m']/2+6: o.append((r['species'],round(u,2),round(v,2),float(r['crown_m'])))
json.dump(o,open(D+'/species.json','w')); print([q for q in o if q[0]!='shrub'])
print([p for p in S['plants'] if p[0].startswith('tree')], {p[0] for p in S['plants']})
