# cut + scene of a node window.  python run.py NAME cx cy waterdir [size] 
import os,sys,time,pickle
os.environ['HOME']='/home/user/h2'; sys.path.insert(0,'sc')
import bergama_edge_blocks_v2 as B, bergama_edge_scene_v1 as SC
def cut(name,at,water,size,season='winter',scene=None,redo=False):
    B.BLOCKS[name]=dict(at=at,water=water,season=season,size=size); B.PX=(3840,2160); fp=B.WORK+'/block_%s.pkl'%name
    if redo or not os.path.exists(fp):
        t=time.time(); b=B.block(name)
        for L in b['faces'].values(): L[:]=[(v,q,{k:e.get(k) for k in('g','type','mat','lib','src','layer','id','own')}) for v,q,e in L]
        pickle.dump(b,open(fp,'wb')); print('cut %.0f s'%(time.time()-t))
    b=pickle.load(open(fp,'rb')); b['px']=B.PX; print({k:sum(len(t) for _,t,_ in v) for k,v in b['faces'].items()})
    return b,SC,B
if __name__=='__main__':
    n,x,y,w=sys.argv[1],*[float(v) for v in sys.argv[2:5]]; s=float(sys.argv[5]) if len(sys.argv)>5 else 48
    b,SC,B=cut(n,(x,y),w,s,redo=True)
    r=SC.build(b,B.log); SC.preview(*r,path=B.WORK+'/'+n+'/check.png',W=1600)
