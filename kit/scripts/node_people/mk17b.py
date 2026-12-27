# data of one node window: site + surroundings + objects + canopies + buildings, model coordinates
import pickle,sys,json,re,numpy as np,collections
sys.path.insert(0,'sc'); import bergama_edge_geo_v1 as G
W='/home/user/h2/Downloads/Bergama/cached/edge_blocks/'
def make(cx,cy,R):
    x,y=cx-30300,cy-31800; near=lambda b:b[3]>x-R and b[0]<x+R and b[4]>y-R and b[1]<y+R
    P=pickle.load(open('prop17.pkl','rb')); X=pickle.load(open('ctx.pkl','rb')); O=pickle.load(open('objs_el.pkl','rb')); L=pickle.load(open(__import__('os').environ.get('BLD','bld.pkl'),'rb'))
    S=P['attr']['Surface']; el=[]; OUT=set(json.load(open(__import__('os').environ['OUT']))) if 'OUT' in __import__('os').environ else set()
    for e in P['el']:
        if not near(e['box']) or e['g'] in OUT: continue
        if 'Buildings' in e['layer']: e['role']='tile' if 'clay' in (e.get('mat') or '') else 'plaster'; e['bld']=1
        if 'GREENHOUSE' in (e.get('id') or '') and e.get('mat')=='Glass': e['role']='glass'; e['bld']=1; e['own']='n6'
        el.append(e)
    col={'BGA flower white':'hex_E9E6DC','BGA flower violet':'hex_8A7BA8','BGA flower pink':'hex_CF9DA6','BGA flower leaves green':'hex_66763F','BGA flower pale blue':'hex_9AA9C6','BGA flower leaves grey green':'hex_7F8A68','BGA flower purple':'hex_8E5B86',
         'Heritage wedge stone':'hex_B7A88F','Heritage brick':'hex_A66E54','Heritage dressed stone':'hex_C3B69E','Heritage yellow stone':'hex_CDB98F','Heritage andesite':'hex_8C837C','Heritage minaret stone':'hex_CFC3AC','Heritage roof tile':'hex_A8644A','Heritage metal':'hex_6E7F86','Heritage dark opening':'hex_2B2A28','Heritage plaster grille':'hex_DDD6C8','Heritage andesite dark':'hex_6F6862','Heritage bridge stone':'hex_B7A88F','Heritage render':'hex_D8CDB8','Heritage timber':'timber',
         'Paint - Sand Beige':'hex_D8C9A6','Paint - Peach':'hex_C98F6B','Paint - Glossy White':'hex_F2F1EC','Metal - Fence Chainlink':'chain','Glass - Blue':'glass','Market Stall Shelter 01':'timber','Market Stall Shelter 02':'hex_E7DFCF','Bergama shading frame grey':'metal','Stone - Granite Gray':'hex_A9A6A0','Stone - Marble Carrara White':'hex_E5E3DE','Water - Pond':'hex_7E99A0'}
    col.update({'Market Umbrella White 0%d'%i:'hex_ECE8DD' for i in range(1,7)})
    def rl(s):
        if s in col: return col[s]
        s=(s or '').lower(); return 'timber' if 'wood' in s else 'metal' if any(k in s for k in('metal','paint','steel','alu')) else 'terrace'
    c=collections.Counter()
    for e in O:
        if not near(e['box']) or 'Balcony' in e['lib'] or 'Boulder' in e['lib'] or (abs((e['box'][0]+e['box'][3])/2+555)<1.2 and abs((e['box'][1]+e['box'][4])/2-800)<1.2 and 'Table with' in e['lib']): continue
        for b in e['bodies']:
            r='ROLE:'+rl(b['surf']); S[r.upper()]=r; c[(e['lib'],b['surf'],r)]+=1
            for p in b['polygons']: p['surfaceId']={'guid':r}
        el.append(e)
    print(c.most_common(30))
    pickle.dump(dict(attr=P['attr'],el=el,plants=[p for p in P['plants'] if p['origin'] and p['lib'].startswith(('Tree Model','Pine Tree','Plant ','BGA Reed','BGA Shrub')) and abs(p['origin']['x']-x)<R and abs(p['origin']['y']-y)<R]),open(W+'geo_proposal.pkl','wb'),4)
    E=[]
    for e in X['el']:
        if not near(e['box']) or e['g'] in OUT: continue
        if 'Buildings' in e['layer']: e['role']='tile' if 'clay' in (e.get('mat') or '') else 'brickred' if 'historic' in (e.get('mat') or '') else 'plaster'; e['bld']=1
        E.append(e)
    pickle.dump(dict(X,el=E,plants=[p for p in X['plants'] if p['origin'] and p['lib'].startswith(('Tree','Pine')) and abs(p['origin']['x']-x)<R and abs(p['origin']['y']-y)<R]),open(W+'geo_context.pkl','wb'),4)
    print('site',len(el),'ctx',len(E))
    # canopies + buildings: separate shells
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as CC
    MAT=json.load(open('bmat.json')) if False else None; C=[]; mats=collections.Counter()
    for k,LL in L.items():
        for kind,lay,mat,V,F in LL:
            U,inv=np.unique(np.round(V,4),axis=0,return_inverse=True); T=np.asarray(inv).reshape(-1)[F]; T=T[(T[:,0]!=T[:,1])&(T[:,1]!=T[:,2])&(T[:,0]!=T[:,2])]
            A=U[T]; m=(A[...,0].max(1)>x-R)&(A[...,0].min(1)<x+R)&(A[...,1].max(1)>y-R)&(A[...,1].min(1)<y+R)
            if not m.any(): continue
            n,lb=CC(coo_matrix((np.ones(2*len(T)),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),shape=(len(U),)*2),directed=False); lt=lb[T[:,0]]; keep=np.isin(lt,np.unique(lt[m])); T,lt=T[keep],lt[keep]; o=np.argsort(lt,kind='stable'); T,lt=T[o],lt[o]; cut=np.flatnonzero(np.diff(lt))+1
            q=mat.lower(); l=lay.lower()
            if k=='canopies': r=None
            elif k=='ka': r='timber' if 'timber' in mat else 'hex_'+mat[3:]
            elif 'glass' in q: r='glass'
            elif 'outdoor' in l: r='pavers'
            elif 'roof' in kind.lower() or 'roof' in l: r='timber_roof' if 'wood' in q else 'roofskin'
            elif 'wood' in q: r='timber'
            elif 'metal' in q or 'iron' in q or 'steel' in q: r='metal'
            elif 'stone' in q: r='pavers'
            elif 'tile' in q: r='floor'
            elif 'cobalt' in q: r='hex_5C7A86'
            elif 'leather' in q: r='hex_9C6B4A'
            elif 'ivory black' in q or 'dark' in q: r='hex_3A3B3C'
            else: r='plaster'
            mats[(k,kind,lay,mat,r)]+=len(cut)+1
            for i,t in enumerate(np.split(T,cut)):
                qv,t2=np.unique(t,return_inverse=True); p=U[qv]; lo,hi=p.min(0),p.max(0)
                e=dict(g='%s-%s-%d'%(k,kind[:8],i),type=kind.title(),layer=lay,id='',mat=mat,lib='',box=[*lo,*hi],bodies=[dict(vertices=[dict(x=float(a),y=float(b),z=float(h)) for a,b,h in p],polygons=[dict(vertexIds=[int(z) for z in f]) for f in np.asarray(t2).reshape(-1,3)])])
                if r: e['role']=r; e['bld']=1; e['own']=k
                C.append(e)
    for q in mats.most_common(70): print(q)
    pickle.dump(dict(attr=P['attr'],el=C,plants=[]),open(W+'geo_canopies.pkl','wb'),4); print('built',len(C))
if __name__=='__main__': make(*[float(v) for v in sys.argv[1:4]])
