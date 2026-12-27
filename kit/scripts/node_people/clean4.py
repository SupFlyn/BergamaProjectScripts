# N4 version 3 (Aras 27 Dec): marked walls and cut remains out -> bld_n4e.pkl; list of left out site elements -> out_n4.json
import pickle,json,numpy as np,math
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as CC
a=math.radians(-155);X=np.array((math.cos(a),math.sin(a)));Y=np.array((-X[1],X[0]));o=np.array((30210,31935.))-(30300,31800); ids=[]
for e in pickle.load(open('ctx.pkl','rb'))['el']:
    if (e.get('id') or '') in('MF-ctxwall-115','MF-ctxwall-116'): ids.append(e['g'])
    elif 'Buildings' in e['layer']:
        V=np.array([(v['x'],v['y']) for q in e.get('bodies',[]) for v in q['vertices']])
        if len(V):
            m=(V.min(0)+V.max(0))/2-o; x,y=m@X,m@Y
            if (-60<x<-28 and -115<y<-82) or (40<x<62 and -106<y<-78): ids.append(e['g'])
json.dump(ids,open('out_n4.json','w')); print('site elements out',len(ids))
B=pickle.load(open('bld.pkl','rb')); out=[]; n0=0
for kd,l,m,V,F in B['ka']:
    V=np.asarray(V)
    if kd=='courts' and m=='KA_C3B69E': V=V.copy(); V[abs(V[:,2]-66.86)<.006,2]+=.04
    if kd=='towers':
        U,i=np.unique(np.round(V,4),axis=0,return_inverse=True); T=i.reshape(-1)[F]; n,lb=CC(coo_matrix((np.ones(2*len(T)),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),shape=(len(U),)*2),directed=False); d=U[:,:2]-o; x,y=d@X,d@Y; lt=lb[T[:,0]]
        f=lambda fn,v,s: (lambda z:(fn.at(z,lb,v),z)[1])(np.full(n,s)); x0,x1,y0,z1=f(np.minimum,x,9e9),f(np.maximum,x,-9e9),f(np.minimum,y,9e9),f(np.maximum,U[:,2],-9e9)
        g=((x0+x1)/2<-45)&(z1>68); n0+=int(g[np.unique(lt)].sum()); T=T[~g[lt]]; V,F=U,T
        if not len(F): continue
    out.append((kd,l,m,V,F))
B['ka']=out; pickle.dump(B,open('bld_n4e.pkl','wb'),4); print('tower pieces out',n0)
