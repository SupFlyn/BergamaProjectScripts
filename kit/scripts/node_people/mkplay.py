# playground of node 1 as drawn on the masterplan layers3000 (not in the site model yet) + colours of the two courts -> play.glb
import sys,math,json,numpy as np,trimesh; sys.path.insert(0,'sc'); import bergama_edge_scene_v1 as SC
sys.argv=['place.py','N1']; src=open('place.py').read(); a=src.index('g=trimesh.load'); b=src.index('out=[]; mod='); D='B/N1'; mid=np.array((0,0,79.)); exec(src[a:b])
t,box,ball=SC.tube,SC.soft_box,SC.ball; G={}
def put(col,m,x=0,y=0,z=0,h=0):
    m=m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(h),(0,0,1))); m.apply_translation((x,y,z)); G.setdefault('site__'+col,[]).append(m)
W,R,Gy,Y,B_='timber','hex_A8574A','metal','hex_D3A24E','hex_5C7A86'
bx=lambda sx,sy,sz,c:box(sx,sy,sz,c,12)
def tower(x,y):
    z=ground(x,y); P=lambda c,m:put(c,m,x,y,z)
    for i in(-1.2,1.2):
        for j in(-1.2,1.2): P(W,t((i,j,0),(i,j,3.0),.06,10))
    P(W,bx(2.5,2.5,.08,(0,0,1.45)))
    for k in(0,1):      # roof
        s=1 if k else -1; m=trimesh.Trimesh([(s*1.45,-1.45,2.85),(s*1.45,1.45,2.85),(0,1.45,3.75),(0,-1.45,3.75)],[(0,1,2),(0,2,3)]); P(R,trimesh.creation.extrude_triangulation(np.array([(0,0),(1.71,0),(1.71,2.9),(0,2.9)]),np.array([(0,1,2),(0,2,3)]),.05).apply_transform(np.array(((-s*.8480,0,.53*s,s*1.45),(0,1,0,-1.45),(.53,0,.848,2.85),(0,0,0,1)))) if 1 else m)
    for i in(-1.2,1.2):
        for q in(1.75,2.05,2.35): P(W,t((i,-1.2,q),(i,1.2,q),.025,8)) if i<0 else None
    # slide towards the courts (+x)
    for q in(-.32,.32): P(Y,trimesh.creation.box((4.2,.04,.24),trimesh.transformations.rotation_matrix(.36,(0,1,0),(0,0,0))).apply_translation((3.1,q,.85)))
    P(Y,trimesh.creation.box((4.2,.62,.04),trimesh.transformations.rotation_matrix(.36,(0,1,0),(0,0,0))).apply_translation((3.1,0,.76)))
    # ladder on the other side
    for q in(-.3,.3): P(W,t((-1.25,q,1.5),(-2.4,q,0),.04,8))
    for k in range(5): P(W,t((-1.25-.23*k,-.3,1.4-.3*k),(-1.25-.23*k,.3,1.4-.3*k),.03,8))
    # bars (to +y)
    for q in(-.55,.55):
        P(B_,t((q,1.25,2.3),(q,6.2,2.3),.04,10)); P(B_,t((q,6.2,0),(q,6.2,2.3),.05,10))
    for k in range(12): P(B_,t((-.55,1.6+.4*k,2.3),(.55,1.6+.4*k,2.3),.022,8))
    # hanging bridge with steps (to -y)
    for q in(-.5,.5):
        P(B_,t((q,-1.25,2.2),(q,-5.4,2.2),.04,10)); P(B_,t((q,-5.4,0),(q,-5.4,2.25),.05,10))
        for k in range(5): P(Gy,t((q,-1.9-.75*k,2.2),(q,-1.9-.75*k,.75),.01,6))
    for k in range(5): P(W,bx(1.0,.34,.05,(0,-1.9-.75*k,.72)))
tower(3.5,76.5)
def frame(x,y):         # long climbing frame with ramp
    z=ground(x,y); P=lambda c,m:put(c,m,x,y,z)
    for i in(-1.4,1.4):
        for j in(-.85,.85): P(W,t((i,j,0),(i,j,1.9),.055,10))
    P(W,bx(2.9,1.8,.08,(0,0,1.05)))
    for j in(-.85,.85): P(W,t((-1.4,j,1.8),(1.4,j,1.8),.03,8)); P(W,t((-1.4,j,1.45),(1.4,j,1.45),.025,8))
    P(Y,trimesh.creation.box((2.4,.75,.05),trimesh.transformations.rotation_matrix(.46,(0,1,0))).apply_translation((2.45,0,.55)))
    P(W,trimesh.creation.box((2.4,1.5,.06),trimesh.transformations.rotation_matrix(-.46,(0,1,0))).apply_translation((-2.45,0,.52)))
    for k in range(5): P(R,box(.14,.14,.1,(-1.7-.4*k,.35*(-1)**k,.95-.2*k),4))
frame(2.6,61.7)
x,y=.9,57.7; z=max(ground(x+i,y+j) for i in(-1.7,1.7) for j in(-1.2,1.2))-.06      # sand pit
for s in(-1,1): put(W,bx(3.4,.18,.28,(0,s*1.2,.12)),x,y,z); put(W,bx(.18,2.4,.28,(s*1.62,0,.12)),x,y,z)
put('hex_D9C9A3',trimesh.creation.box((3.2,2.3,.12)),x,y,z+.06)
x,y=4.9,57.7; z=ground(x,y); m=trimesh.creation.cylinder(1.35,.07,sections=40); m.apply_translation((0,0,.16)); put(B_,m,x,y,z); put(Gy,t((0,0,0),(0,0,.95),.05,12),x,y,z)      # carousel
for k in range(6):
    q=k*math.pi/3; e=(1.22*math.cos(q),1.22*math.sin(q)); put(Y,t((*e,.18),(*e,.92),.022,8),x,y,z); put(Y,t((*e,.92),(0,0,.92),.022,8),x,y,z)
for k,q in enumerate(np.linspace(0,1,7)): m=trimesh.creation.cylinder(.32,.18+.1*(k%3),sections=24); X,Y_=9+2.2*q+.3*(-1)**k*.5,61.1+4.6*q; put((Y,R,B_)[k%3],m,X,Y_,ground(X,Y_)+.12)
def spring(x,y,c,h):
    z=ground(x,y); put(Gy,t((0,0,0),(0,0,.4),.07,10),x,y,z); put(c,box(.85,.22,.34,(0,0,.58),3),x,y,z,h); put(c,box(.2,.16,.42,(.38,0,.86),3),x,y,z,h); put(Gy,t((.25,-.22,.85),(.25,.22,.85),.02,8),x,y,z,h)
spring(10.1,70.8,R,30); spring(6.0,82.2,B_,200); spring(7.9,82.2,Y,160)
y=61.6; SC.bench(lambda c,m:put('timber' if 'timber' in c else Gy,m,-2.6,y,ground(-2.6,y),0),2.4)
def court(cx,cy,l,w,h):
    z=float(np.median([ground(cx+i,cy+j) for i in(-2,0,2) for j in(-1.5,1.5)])); P=lambda c,sx,sy,x,y,q:put(c,trimesh.creation.box((sx,sy,.006)),cx+x*math.cos(math.radians(h))-y*math.sin(math.radians(h)),cy+x*math.sin(math.radians(h))+y*math.cos(math.radians(h)),z+q,h)
    P('hex_7E8F86',w,l,0,0,.004); P('hex_A4B1A8',w*.72,l*.84,0,0,.010); c='hex_F4F3EE'; e=.07 if l>12 else .05
    for q in(-1,1): P(c,w*.72,e,0,q*l*.42,.016); P(c,e,l*.84,q*w*.36,0,.016); P(c,w*.34,e,0,q*l*.32,.016); P(c,e,l*.1,w*.17,q*l*.37,.016); P(c,e,l*.1,-w*.17,q*l*.37,.016)
    P(c,w*.72,e,0,0,.016); m=trimesh.creation.annulus(w*.12-e,w*.12,.006,sections=48); m.apply_translation((cx,cy,z+.016)); G.setdefault('site__'+c,[]).append(m)
import pickle,cv2
O=pickle.load(open('objs_el.pkl','rb')); S=json.load(open(D+'/scene.json')); X0,Y0=S['centre_survey']; an=math.radians(-140); c_,s_=math.cos(an),math.sin(an)
for e in O:
    if 'court' in e['lib']:
        P_=np.array([(q['x'],q['y'],q['z']) for b in e['bodies'] for q in b['vertices']]); X=P_[:,0]+30300-X0; Y_=P_[:,1]+31800-Y0; U=np.c_[X*c_+Y_*s_,-X*s_+Y_*c_]; m=U.mean(0)
        if abs(m[0])<42 and abs(m[1])<84:
            q=U[P_[:,2]<P_[:,2].min()+.35].astype(np.float32); r=cv2.minAreaRect(q); print('court',r); (cx,cy),(p,o),h=r
            court(cx,cy,max(p,o),min(p,o),h if o>p else h-90)
for d in(0,): pass
s=trimesh.Scene()
for k,L in G.items(): m=trimesh.util.concatenate(L); V=m.vertices; s.add_geometry(trimesh.Trimesh(np.c_[V[:,0],V[:,2],-V[:,1]],m.faces,process=False),node_name=k+'_play',geom_name=k)
s.export(D+'/play.glb'); print({k:len(v) for k,v in G.items()})
