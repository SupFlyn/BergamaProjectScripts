# objects and furniture of a node in block metres: python local.py N1
import sys,json,pickle,math,numpy as np
S=json.load(open('B/%s/scene.json'%sys.argv[1])); c=np.array(S['centre_survey'])-(30300,31800); a=math.radians(S['direction_land_to_water_deg']); R=np.array(((math.cos(a),math.sin(a)),(-math.sin(a),math.cos(a)))); H=S['rect']
for p in pickle.load(open('prop17.pkl','rb'))['plants']:
    if p['lib'].startswith(('Plant','BGA Flow','BGA Reed','BGA Shrub','Tree','Pine','BGA Boul')): continue
    q=R@(np.array((p['origin']['x'],p['origin']['y']))-c)
    if abs(q[0])<H[0] and abs(q[1])<H[1]: print(p['lib'][:22],p['id'][:30],q.round(1),round(p['origin']['z'],2),round(math.degrees(p['angle'])-S['direction_land_to_water_deg'])%360,[round(v,2) for v in p['dim'].values()])
