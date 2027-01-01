import sys,json,pickle,math,numpy as np,collections,re
S=json.load(open('B/%s/scene.json'%sys.argv[1])); c=np.array(S['centre_survey'])-(30300,31800); a=math.radians(S['direction_land_to_water_deg']); R=np.array(((math.cos(a),math.sin(a)),(-math.sin(a),math.cos(a)))); H=S['rect']; D=collections.defaultdict(list)
for e in pickle.load(open('prop17.pkl','rb'))['el']:
    if e['type'] not in('Morph','Railing') or 'furniture' not in e['layer'].lower(): continue
    b=e['box']; q=R@(np.array(((b[0]+b[3])/2,(b[1]+b[4])/2))-c)
    if abs(q[0])<H[0] and abs(q[1])<H[1]: D[e['type'],re.sub(r'-?\d+.*$','',e['id'])].append((*q.round(1).tolist(),round(b[5]-b[2],2),e['mat'],e['id'][-14:]))
for k,v in D.items(): print(k,len(v),v[:12])
