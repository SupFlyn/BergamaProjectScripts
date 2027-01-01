# colours of the two courts as on the masterplan, without nets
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
