# block 23.5 m deeper towards the river: its centre moved 11.75 m, old places below
_p,_g=put,ground
def put(col,m,x=0,y=0,z=0,h=0): _p(col,m,x-11.75,y,z,h)
def ground(x,y): return _g(x-11.75,y)
# crops of site 34 at their places in the model (crops34.json from mkprop34.py): one kind per field or bed, rows of earth under them
import json as _J
_S=_J.load(open('B/N6/scene.json')); _c=np.array(_S['centre_survey'])-(30300,31800); _a=math.radians(_S['direction_land_to_water_deg']); _R=np.array(((math.cos(_a),math.sin(_a)),(-math.sin(_a),math.cos(_a))))
K=[(k[0],*(_R@(np.array(k[2:4])-_c)),k[4],k[5]) for k in _J.load(open('crops34.json'))]
_G=[]                                                   # neighbours closer than 1.35 m belong together
_left=set(range(len(K))); _X=np.array([k[1:3] for k in K]); _in=np.array([k[0].startswith('GREENHOUSE') for k in K])
while _left:
    g_=[_left.pop()]; n_=0
    while n_<len(g_):
        d_=np.hypot(*(_X-_X[g_[n_]]).T); new_=[i for i in np.flatnonzero((d_<(.95 if _in[g_[n_]] else 1.35))&(_in==_in[g_[n_]])) if i in _left]; g_+=new_; _left-=set(new_); n_+=1
    _G.append(g_)
_G.sort(key=lambda g_:(-len(g_),_X[g_].mean(0)[1])); print('crop groups',[len(g_) for g_ in _G])
LOOK=[('hex_7F9A4A',None,1.0),('hex_6B8F45','hex_BE9557',1.9),('hex_9DB068',None,1.0),('hex_8FA65A',None,1.0),('hex_5F7F3C','hex_8E4F46',1.7),('hex_6E5A78',None,1.0),('hex_7F9A4A','hex_BE9557',1.5),('hex_5F7F3C',None,1.1)]
for n_,g_ in enumerate(_G):
    crop,fr,tall=LOOK[n_%8]; X_=_X[g_]; e_=np.linalg.svd(X_-X_.mean(0),full_matrices=False)[2][0] if len(g_)>2 else np.array((1,0)); h_=math.degrees(math.atan2(e_[1],e_[0]))
    for i in g_:
        x,y,z,s_=K[i][1:]; r=.17*rng.uniform(.8,1.2)*(1.15 if not _in[i] else .9)
        if not _in[i]: _p('hex_6B5338',bx(1.06,.5,.16,(0,0,.05)),x,y,z,h_)
        m=ball((0,0,0),1,1); m.apply_scale((r,r,r*tall)); _p(crop,m,x+rng.uniform(-.05,.05),y+rng.uniform(-.05,.05),z+(.1 if not _in[i] else 0)+r*tall*.8)
        if fr and rng.random()<.6: _p(fr,ball((rng.uniform(-r,r)*.7,rng.uniform(-r,r)*.7,.15+r*tall*1.5),.055,1),x,y,z)
_q=_J.load(open('/mnt/project-files/final_review_2026-12-23/master_fix/rebuild_guide_2026-12-25/site34/OBJECTS_34_fields.json'))['boxes_replace']
for n_,t_ in enumerate(_q):                             # the six raised beds
    C_=np.array([_R@(np.array(p)-_c) for p in t_['corners']]); u_,w_=C_[1]-C_[0],C_[3]-C_[0]; lu,lw=np.hypot(*u_),np.hypot(*w_); crop=('hex_7F9A4A','hex_8FA65A','hex_5F7F3C','hex_8E6A7A','hex_6B8F45','hex_7F9A4A')[n_]
    for i in np.arange(.3,lu-.2,.45):
        for j in np.arange(.3,lw-.2,.42): r=rng.uniform(.13,.2); q=C_[0]+u_*i/lu+w_*j/lw; _p(crop,ball((0,0,r*.6),r,1),*q,t_['z1'])
table(34.9,57,96); bench(36.6,53.5,96)      # seed exchange beside the fields
# greenhouses: glazing bars on roofs and end walls, planting beds inside (the model has plain faces)
def house(c1,r1,c2,L,zf,ze,zr,n=12,col='hex_E8E4DA'):     # end wall corners c1,c2, ridge point r1, L = vector along the ridge
    P=lambda q,z,k:(q[0]+L[0]*k,q[1]+L[1]*k,z); b=lambda p,q,r=.035:put(col,t(p,q,r,6))
    for i in range(n+1): k=i/n; e=.06 if i in(0,n) else .035; b(P(c1,ze+.05,k),P(r1,zr+.05,k),e); b(P(r1,zr+.05,k),P(c2,ze+.05,k),e); b(P(c1,zf,k),P(c1,ze,k),e); b(P(c2,zf,k),P(c2,ze,k),e)
    for f in(0,.33,.66,1):
        for c in(c1,c2): q=(c[0]+(r1[0]-c[0])*f,c[1]+(r1[1]-c[1])*f); z=ze+(zr-ze)*f+.05; b(P(q,z,0),P(q,z,1),.06 if f in(0,1) else .035)
    for k in(-.004,1.004):
        for i in range(1,10):
            f=i/10; q=(c1[0]+(c2[0]-c1[0])*f,c1[1]+(c2[1]-c1[1])*f); b(P(q,zf,k),P(q,ze+(zr-ze)*(1-abs(2*f-1)),k))
        b(P(c1,zf+1.5,k),P(c2,zf+1.5,k))
# house(...) is no longer called: both greenhouses are modelled in detail since the final site 34
