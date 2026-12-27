# pieces drawn on the masterplan layers3000 that the site model does not have, for one wide node block -> play.glb.  python extras.py N2
import sys,math,json,numpy as np,trimesh,importlib; sys.path.insert(0,'sc'); import bergama_edge_scene_v1 as SC
N=sys.argv[1]; sys.argv=['place.py',N]; src=open('place.py').read(); a=src.index('g=trimesh.load'); b=src.index('out=[]; mod='); D='B/'+N; mid=np.array((0,0,79.)); exec(src[a:b])
t,box,ball=SC.tube,SC.soft_box,SC.ball; G={}; rng=np.random.default_rng(5)
def put(col,m,x=0,y=0,z=0,h=0):
    m=m.copy(); m.apply_transform(trimesh.transformations.rotation_matrix(math.radians(h),(0,0,1))); m.apply_translation((x,y,z)); G.setdefault('site__'+col,[]).append(m)
W,Gy='timber','metal'; bx=lambda sx,sy,sz,c:box(sx,sy,sz,c,12); GOODS=['hex_A8574A','hex_D3A24E','hex_7F8A48','hex_C9793F','hex_8E5B66','hex_E3D9BF']
def table(x,y,h,l=3.6):      # market table with crates, long side along h
    z=ground(x,y); put(W,bx(l,1.1,.06,(0,0,.82)),x,y,z,h)
    for i in(-l/2+.15,l/2-.15):
        for j in(-.45,.45): put(W,bx(.07,.07,.8,(i,j,.4)),x,y,z,h)
    for i in range(int(l/.6)):
        for j in(-.26,.26):
            c=(-l/2+.33+i*.59,j); put(W,bx(.5,.44,.12,(*c,.91)),x,y,z,h); g=GOODS[rng.integers(6)]
            for q in range(7): put(g,ball((c[0]+rng.uniform(-.17,.17),c[1]+rng.uniform(-.14,.14),1.0),.075,1),x,y,z,h)
def bench(x,y,h,l=2.4): z=ground(x,y); SC.bench(lambda c,m:put(W if 'timber' in c else Gy,m,x,y,z,h-90),l)
def planterbench(x,y,h):
    bench(x,y,h); z=ground(x,y)
    for q in(-1.65,1.65):
        put('hex_A9A6A0',bx(.7,.7,.5,(q,0,.25)),x,y,z,h)
        for k in range(9): put('hex_66763F',ball((q+rng.uniform(-.22,.22),rng.uniform(-.22,.22),.6+rng.uniform(0,.2)),.16,1),x,y,z,h)
def kiosk(x,y,h,l=5.0,d=2.2):     # long side along h, open to the side h-90
    z=ground(x,y); P=lambda c,m:put(c,m,x,y,z,h); P(W,bx(l,.08,2.5,(0,d/2,1.25))); [P(W,bx(.08,d,2.5,(i,0,1.25))) for i in(-l/2,l/2)]; P(W,bx(l,.5,.08,(0,-d/2,1.05))); P(W,bx(l,.06,1.0,(0,-d/2+.1,.5))); P(W,bx(l+.5,d+1.3,.12,(0,-.3,2.6)))
    for i in np.arange(-l/2+.5,l/2-.3,.5): P(GOODS[rng.integers(6)],bx(.3,.3,.2,(i,-d/2,1.18)))
def fountain(x,y): z=ground(x,y); put('hex_A9A6A0',trimesh.creation.cylinder(.28,.9,sections=24),x,y,z+.45); put('hex_A9A6A0',trimesh.creation.cylinder(.45,.14,sections=24),x,y,z+.95); put(Gy,t((.2,0,1.0),(0,0,1.25),.025,8),x,y,z)
def bed(x,y,h,l,w,crop='hex_66763F',c2=None):     # crop bed with rows of plants
    z=ground(x,y); put(W,bx(l,w,.35,(0,0,.17)),x,y,z,h); put('hex_6B5338',bx(l-.14,w-.14,.04,(0,0,.36)),x,y,z,h)
    for i in np.arange(-l/2+.3,l/2-.2,.45):
        for j in np.arange(-w/2+.3,w/2-.2,.42): r=rng.uniform(.13,.2); put(crop,ball((i,j,.36+r*.8),r,1),x,y,z,h); (c2 and rng.random()<.5) and put(c2,ball((i+.06,j-.06,.36+r*1.6),.06,1),x,y,z,h)
def cafe(x,y,h=0,n=3):       # round table with chairs
    z=ground(x,y); put('hex_E8E4DA',trimesh.creation.cylinder(.42,.04,sections=24),x,y,z+.73); put(Gy,trimesh.creation.cylinder(.03,.72,sections=8),x,y,z+.36); put(Gy,trimesh.creation.cylinder(.22,.03,sections=16),x,y,z+.02)
    for i in range(n):
        a=math.radians(h+360*i/n); q,w=x+.85*math.cos(a),y+.85*math.sin(a); zz=ground(q,w); P=lambda c,m:put(c,m,q,w,zz,h+360*i/n); P(W,bx(.42,.42,.04,(0,0,.45))); P(W,bx(.04,.42,.34,(.2,0,.74)))
        for u in(-.17,.17):
            for v in(-.17,.17): P(Gy,t((u,v,0),(u,v,.45),.015,6))
def star(x,y,h=20):      # square table with four benches
    z=ground(x,y); put(W,bx(1.5,1.5,.07,(0,0,.74)),x,y,z,h); put(W,bx(.5,.5,.7,(0,0,.36)),x,y,z,h)
    for i in range(4): put(W,bx(.42,1.5,.07,(1.25,0,.45)),x,y,z,h+90*i); [put(W,bx(.36,.08,.42,(1.25,v,.21)),x,y,z,h+90*i) for v in(-.55,.55)]
def rack(x,y,h,n=6):
    for i in range(n): a=math.radians(h); q,w=x+(i-(n-1)/2)*.8*math.cos(a),y+(i-(n-1)/2)*.8*math.sin(a); z=ground(q,w); put(Gy,t((0,-.35,0),(0,-.35,.8),.022,8),q,w,z,h); put(Gy,t((0,.35,0),(0,.35,.8),.022,8),q,w,z,h); put(Gy,t((0,-.35,.8),(0,.35,.8),.022,8),q,w,z,h)
def field(x,y,h,l,w,crop,fr=None,gap=1.0,r=.17,tall=1.0):       # rows of plants along h
    a=math.radians(h); f=lambda i,j:(x+i*math.cos(a)-j*math.sin(a),y+i*math.sin(a)+j*math.cos(a))
    for j in np.arange(-w/2+gap/2,w/2-.1,gap):
        for i in np.arange(-l/2+1,l/2-.5,2.0): q=f(i,j); put('hex_6B5338',bx(2.05,.5,.16,(0,0,.05)),*q,ground(*q),h)
        for i in np.arange(-l/2+.3,l/2-.2,.5):
            q=f(i+rng.uniform(-.06,.06),j); z=ground(*q); R_=r*rng.uniform(.8,1.2); m=ball((0,0,0),1,1); m.apply_scale((R_,R_,R_*tall)); put(crop,m,*q,z+.1+R_*tall*.8)
            if fr and rng.random()<.6: put(fr,ball((rng.uniform(-r,r)*.7,rng.uniform(-r,r)*.7,.15+R_*tall*1.5),.055,1),*q,z)
exec(open('ex_%s.py'%N.lower()).read())
s=trimesh.Scene()
for k,L in G.items(): m=trimesh.util.concatenate(L); V=m.vertices; s.add_geometry(trimesh.Trimesh(np.c_[V[:,0],V[:,2],-V[:,1]],m.faces,process=False),node_name=k+'_play',geom_name=k)
s.export(D+'/play.glb'); print({k:len(v) for k,v in G.items()})
