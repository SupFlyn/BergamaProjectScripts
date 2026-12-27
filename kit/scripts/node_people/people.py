# drawn people: flat silhouettes projected from posed figures and things, seen from low, as vector outlines (metres, y up, 0,0 = place on the ground)
import sys,math,re; sys.path.insert(0,'/home/user/w/sc')
import numpy as np,cv2,trimesh
import bergama_people_kit_v1 as PK, bergama_edge_scene_v1 as SC
WORK='/home/user/h2/Downloads/Bergama/cached/edge_blocks'; F=150; SS=8
def L(ank,wr,foot=None,kp=None,ep=None,hand=None,short=0): return ank,wr,foot,kp,ep,hand,short
Z=.095
# hip centre, lean forward, share of the lean for the head, left (ankle, wrist), right (ankle, wrist); front = -y, metres for a person of 1.77 m
POSE=dict(
 shoot=((0,0,1.22),-4,2.5,L((.09,.16,.42),(.10,-.16,2.08),(0,-.06,-.15)),L((-.09,.02,.46),(-.06,-.10,2.14),(0,-.06,-.15))),
 guard=((0,.10,.76),16,.2,L((.30,-.05,Z),(.62,-.22,1.50)),L((-.30,.05,Z),(-.50,-.25,1.78))),
 dribble=((0,.02,.84),24,.3,L((.09,-.36,Z),(.26,-.28,1.10)),L((-.09,.46,.28),(-.24,-.42,.88),(0,-.08,-.14))),
 run=((0,0,.90),14,.2,L((.08,-.42,.24),(.22,.30,1.08),(0,-.15,.04)),L((-.08,.48,.46),(-.16,-.34,1.28),(0,-.03,-.16))),
 pass_=((0,.02,.86),12,.2,L((.12,-.28,Z),(.13,-.60,1.36)),L((-.12,.30,Z+.04),(-.13,-.60,1.36))),
 kick=((0,.04,.88),-8,.2,L((.09,.05,Z),(.55,.05,1.30)),L((-.08,-.56,.36),(-.50,.20,1.20),(0,-.12,.10))),
 wave=((0,0,.91),0,1,L((.09,-.02,Z),(.24,-.04,.86)),L((-.10,.05,Z),(-.40,-.12,1.86),None,None,(-1,0,-.4),(0,0,.17))),
 photo=((0,0,.90),2,1,L((.11,-.05,Z),(.07,-.34,1.50),None,None,(.7,.1,-1)),L((-.11,.08,Z),(-.07,-.34,1.50),None,None,(-.7,.1,-1))),
 push=((0,.03,.89),9,.1,L((.09,-.30,Z),(.20,-.46,1.02)),L((-.09,.38,.20),(-.20,-.46,1.02),(0,-.09,-.13))),
 lead=((0,0,.90),2,.5,L((.09,.34,.17),(.27,.10,.88),(0,-.09,-.13)),L((-.09,-.28,Z),(-.34,-.24,.84))),
 hold=((0,0,.90),0,1,L((.09,.30,.16),(.40,-.02,.84),(0,-.09,-.13),None,(1,.2,-.4)),L((-.09,-.27,Z),(-.27,-.10,.88))),
 up=((0,0,.90),0,1,L((.09,-.26,Z),(.24,.08,.88)),L((-.09,.32,.17),(-.36,.0,1.72),(0,-.09,-.13),None,(-1,0,-.3),(0,0,.17))),
 greet=((0,0,.91),5,.4,L((.10,.04,Z),(.24,-.02,.86)),L((-.10,-.08,Z),(-.08,-.50,1.16))),
 warrior=((0,0,.70),0,1,L((.62,0,Z),(.78,0,1.40),(.15,-.02,-.05),(1,-.2,.5),(1,0,.1),(.17,0,0)),L((-.66,0,Z),(-.78,0,1.40),(-.02,-.16,-.05),(-.2,-1,.3),(-1,0,.1),(-.17,0,0))),
 treepose=((0,0,.91),0,1,L((.03,0,Z),(.05,-.02,2.02),None,None,(1,0,.1),(-.02,0,.17)),L((-.02,-.06,.50),(-.05,-.02,2.02),(.03,-.03,-.16),(-1,-.25,.1),(-1,0,.1),(.02,0,.17))),
 bend=((0,.06,.90),58,.9,L((.28,0,Z),(.34,-.42,.30)),L((-.28,0,Z),(-.20,-.42,.26))),
 lie=((0,0,.12),-80,.85,L((.10,-.58,Z),(.12,.70,.26),None,(.1,-.2,1),(1,.2,.4),(-.1,.03,0)),L((-.12,-.80,Z),(-.12,.70,.26),(0,-.08,.14),(-.15,-.2,1),(-1,.2,.4),(.1,.03,0))),
 lawn=((0,0,.115),-24,-.1,L((.10,-.54,.075),(.27,.40,.10),(.03,-.10,.13),(.15,-.2,1),(.6,1,0),(.05,.10,-.05)),L((-.10,-.78,.075),(-.27,.40,.10),(-.03,-.10,.13),(-.15,-.2,1),(-.6,1,0),(-.05,.10,-.05))),
 knees=((0,0,.115),14,.5,L((.09,-.50,.085),(.10,-.42,.33),(.02,-.155,-.06),(.15,-.3,1),(1,.2,-.3),(-.10,-.03,0)),L((-.09,-.50,.085),(-.10,-.42,.33),(-.02,-.155,-.06),(-.15,-.3,1),(-1,.2,-.3),(.10,-.03,0))),
 cross=((0,0,.12),8,.4,L((-.14,-.36,.09),(.18,-.30,.30),(-.14,-.05,.0),(1,-.5,.12),(1,.2,-.3)),L((.14,-.30,.09),(-.10,-.44,.42),(.14,-.05,.0),(-1,-.5,.12),(-1,.2,-.3))),
 readlawn=((0,0,.12),10,2.2,L((.10,-.46,.085),(.08,-.36,.62),(.02,-.155,-.06),(.15,-.3,1),(1,.2,-.5)),L((-.10,-.50,.085),(-.08,-.36,.62),(-.02,-.155,-.06),(-.15,-.3,1),(-1,.2,-.5))),
 squat=((0,.20,.30),34,.3,L((.11,.09,.105),(.06,-.40,.40),(.05,-.15,-.075),(.45,-1,.35),(.9,.1,-.3)),L((-.11,.09,.105),(-.14,-.38,.30),(-.05,-.15,-.075),(-.45,-1,.35),(-.9,.1,-.3))),
 child_up=((0,0,.92),-4,1.5,L((.10,.05,Z),(.40,-.06,1.86),None,None,(1,0,-.2),(0,0,.17)),L((-.10,-.05,Z),(-.40,-.06,1.86),None,None,(-1,0,-.2),(0,0,.17))),
 skip=((0,0,1.02),4,.4,L((.08,.20,.22),(.55,.0,1.30),(0,-.05,-.15)),L((-.08,-.18,.48),(-.55,.0,1.30),(0,-.10,-.12))),
 leanfwd=((0,.17,.88),17,.6,L((.10,.17,Z),(.13,-.31,1.15)),L((-.10,.03,Z),(-.13,-.31,1.15))),
)
def posed(name,d,key):
    T,lean,nod,LL,RR=POSE[key]; J={s:[np.array(q,float) for q in PK.RIDERS[name][s]] for s in (1,-1)}; mid=lambda i:(J[1][i]+J[-1][i])/2; H0,S0=mid(0),mid(4); top=d['V'][:,2].max(); k=top/1.77; T=np.array(T,float)*k
    a=math.radians(lean); up=lambda b:np.array((0,-math.sin(b),math.cos(b))); Rt=PK._turn(S0-H0,up(a)); Rh=PK._turn(S0-H0,up(a*nod)); Bs=[(H0+(0,0,.03),S0-(0,0,.06),.155*k)]; Bt=[(T+Rt@np.array((0,0,.03)),Rt)]
    hx=float(np.median(d['V'][d['V'][:,2]>top-.2][:,0])); nk=np.array((hx,-.02,S0[2]+.10*k)); Bs.append((nk,np.array((hx,-.05,top-.08)),.11*k)); Bt.append((T+Rt@(nk-H0),Rh))
    for s,(ank,wr_,foot,kp,ep,hand,short) in ((1,LL),(-1,RR)):
        hip,kn,an,toe,sh,el,wr,fi=J[s]; A=T+Rt@((hip-H0)*(1,0,0)); k2,a2=PK._knee(A,np.array(ank,float)*k,np.linalg.norm(kn-hip),np.linalg.norm(an-kn),kp or (s*.12,-1,.05))
        R1=PK._turn(kn-hip,k2-A); Bs+=[(hip-(0,0,.05),kn,.088*k),(kn,an,.062*k),(an,toe,.05*k)]; Bt+=[(A+R1@np.array((0,0,-.05)),R1),(k2,PK._turn(an-kn,a2-k2)),(a2,PK._turn(toe-an,np.array(foot or (s*.04,-.155,-.07),float)))]
        A=T+Rt@(sh-H0); e2,w2=PK._knee(A,np.array(wr_,float)*k,np.linalg.norm(el-sh),np.linalg.norm(wr-el),ep or (s*.6,.5,-.8)); u=np.array(hand,float) if hand else (w2-e2)
        Bs+=[(sh,el,.058*k),(el,wr,.046*k),(wr,fi,.045*k)]; Bt+=[(A,PK._turn(el-sh,e2-A)),(e2,PK._turn(wr-el,w2-e2)),(w2,PK._turn(fi-wr,u))]
    V=d['V'].astype(float); D=[]
    for p,q,r in Bs: w=q-p; t=np.clip((V-p)@w/(w@w),0,1); D.append(np.linalg.norm(V-p-t[:,None]*w,axis=1)/r)
    W=1/np.maximum(np.array(D),.15)**7; W/=W.sum(0); U=np.zeros_like(V)
    for w,(p,_,_),(o,R) in zip(W,Bs,Bt): U+=w[:,None]*((V-p)@R.T+o)
    return U
def tris(what,**k):
    """triangles of one figure or thing; front = -y"""
    n,_,p=what.partition('@')
    if n.startswith('rb_'):
        d=PK.raw(n,WORK)
        if p.startswith('ride'): V=PK.posed(n,d,p)['V']
        elif p: V=posed(n,d,p)
        else: V=d['V']-(0,0,min(0,float(np.percentile(d['V'][:,2],.05))))
        return np.asarray(V)[d['T']]
    M=[]; add=lambda _,m: M.append(m); q=np.array(((0,1,0),(-1,0,0),(0,0,1)),float)       # things of the scene script face +x
    if n=='bicycle': SC.bicycle(add,'5C7A86')
    elif n=='dog': SC.dog(add,'9A7B58',None)
    elif n=='ball': M=[SC.ball((0,0,0),.125,3)]; q=np.eye(3)
    elif n=='stroller':
        t=SC.tube; q=np.eye(3)
        for x in (-.24,.24):
            M+=[SC.ring((x,0,0),.13,.018)]; M[-1].apply_transform(trimesh.transformations.rotation_matrix(math.pi/2,(0,0,1),(x,0,0))); M[-1].apply_translation((0,-.32,.13)); m=M[-1].copy(); m.apply_translation((0,.62,0)); M.append(m)
            M+=[t((x,-.32,.13),(x*.95,.42,1.0),.014),t((x,.30,.13),(x*.9,-.10,.62),.014)]
        M+=[t((-.23,.42,1.0),(.23,.42,1.0),.016),SC.soft_box(.40,.62,.26,(0,-.12,.60),3)]; h=SC.ball((0,0,0),1,3); h.vertices=h.vertices*(.23,.27,.30)+(0,.06,.78); M.append(h)
    elif n=='wheelchair':
        t=SC.tube; q=np.eye(3)
        for x in (-.30,.30):
            r=SC.ring((0,0,0),.29,.016,'z'); r.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2,(0,1,0))); r.apply_translation((x,.10,.30)); M.append(r); c=r.copy(); c.apply_translation((-x,-.10,-.30)); c.apply_scale(.30); c.apply_translation((x*.85,-.42,.09)); M.append(c)
            M+=[t((x,.10,.30),(x+0*x,.10+.28*math.cos(a),.30+.28*math.sin(a)),.005,4) for a in np.linspace(0,2*math.pi,9)[:-1]]; M+=[t((x*.8,.20,.42),(x*.8,.30,.98),.014),t((x*.8,.30,.98),(x*.8,.42,.98),.016),t((x*.8,.20,.42),(x*.8,-.34,.40),.014),t((x*.8,-.34,.40),(x*.8,-.50,.08),.014),t((x*.6,-.62,.07),(x*.6,-.46,.09),.03)]
        M+=[SC.soft_box(.46,.46,.05,(0,-.04,.43),8),SC.soft_box(.46,.04,.42,(0,.25,.70),8)]
    elif n=='mat': M=[trimesh.creation.box((1.9,.65,.012))]; q=np.eye(3)
    elif n=='rug': M=[trimesh.creation.box((2.0,1.7,.012))]; q=np.eye(3)
    elif n=='basket': M=[SC.soft_box(.42,.30,.22,(0,0,.11),4),SC.ring((0,0,.24),.15,.012,'y')]; q=np.eye(3)
    elif n=='book': M=[trimesh.creation.box((.30,.02,.21))]; q=np.eye(3)
    elif n=='table': SC.round_table(add)
    elif n=='chair': SC.chair(add,'46525B')
    elif n=='phone': M=[trimesh.creation.box((.15,.012,.08))]; q=np.eye(3)
    elif n=='pigeon':
        SC.bird(add,'pigeon',__import__('random').Random(3))
    m=trimesh.util.concatenate(M); return (m.vertices@q.T)[m.faces]
def turn(T,head):       # head: direction the front points to, degrees in the block frame
    a=math.radians(head+90); c,s=math.cos(a),math.sin(a); return T@np.array(((c,-s,0),(s,c,0),(0,0,1))).T
AZ=(-1/math.sqrt(2),1/math.sqrt(2))      # the camera looks this way
def outline(parts,elev):
    """parts: triangles already placed around 0,0,0 -> list of rings in metres on the picture (x right, y up)"""
    T=np.concatenate(parts); f=np.array((AZ[0]*math.cos(math.radians(elev)),AZ[1]*math.cos(math.radians(elev)),-math.sin(math.radians(elev)))); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f)
    P=np.stack([T@r,T@u],-1); lo=P.reshape(-1,2).min(0)-.05; hi=P.reshape(-1,2).max(0)+.05; w,h=np.ceil((hi-lo)*F).astype(int); im=np.zeros((h,w),np.uint8); Q=np.round((P-lo)*F*SS).astype(np.int32)
    for t in Q: cv2.fillConvexPoly(im,t,255,cv2.LINE_8,3)
    im=cv2.morphologyEx(im,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)); im=(cv2.GaussianBlur(cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_LINEAR),(0,0),1.6)>127).astype(np.uint8)
    C,_=cv2.findContours(im,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE); out=[]
    for c in C:
        if abs(cv2.contourArea(c))<40: continue
        c=cv2.approxPolyDP(c,.7,True).reshape(-1,2); 
        if len(c)>2: out.append((c+.5)/(2*F)+lo)
    return out
if __name__=='__main__':
    e=float(sys.argv[1]); L_=[('rb_walk_m01@'+k if i%2 else 'rb_stand_f01@'+k) for i,k in enumerate(POSE)]+['rb_child_walk_f01@skip','rb_child_walk_m01@run','rb_child_walk_m01@child_up','rb_walk_m02@ride:40','bicycle','dog','stroller','wheelchair']+sorted(PK.raw('rb_walk_m01',WORK) and PK._K)
    im=np.full((5*330,13*190,3),(70,110,90),np.uint8)
    for i,n in enumerate(L_[:65]):
        R=outline([turn(tris(n),-45+(60 if i%2 else -20) if '@' in n else 20)],e); x,y=(i%13)*190+95,(i//13)*330+290
        cv2.fillPoly(im,[np.round((np.array(r)*(1,-1)*130+(x,y))*8).astype(np.int32) for r in R],(255,255,255),cv2.LINE_AA,3); cv2.putText(im,n[3:],(x-90,y+32),0,.36,(255,255,255),1,cv2.LINE_AA)
    cv2.imwrite('ppl_%d.png'%e,im)
