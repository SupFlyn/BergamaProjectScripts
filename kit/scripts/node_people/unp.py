import json,numpy as np,sys
N=sys.argv[1]; F=json.load(open('frame_%s.json'%N)); S=json.load(open('B/%s/scene.json'%N)); mid=np.array((0,0,S['camera']['mid_z']))
v=np.array(S['camera']['view_direction_local'],float); v/=np.linalg.norm(v); r=np.cross(v,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,v); mid=mid+u*F['UP']; cam=mid-v*300
Z=np.load('depth_%s.npy'%N); Hp,Wp=Z.shape; sc=Wp/F['W']
def at(x,y): k=Wp/2000; X,Y=int(x*k),int(y*k); return cam+r*((X-Wp/2)/sc)+u*((Hp/2-Y)/sc)+v*Z[Y,X]
