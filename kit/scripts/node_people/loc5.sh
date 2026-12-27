. ./env.sh N5
C=$(python3 - <<'P'
import json,numpy as np,math
exec(open('/dev/stdin').read()) if 0 else None
S=json.load(open('B/N5/scene.json')); v=np.array(S['camera']['view_direction_local'],float); v/=np.linalg.norm(v); r=np.cross(v,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,v); p=np.array((9,-17,54.6))-np.array((0,0,79.)); print(p@r,p@u+22.3)
P
)
python3 - $C <<'P' > loc5.txt
import sys; a,b=map(float,sys.argv[1:]); m=2760/222; from PIL import Image
H=Image.open('old5b/N5_a.png').size[1]; w,h=480,360; c=round(1380+a*m)-w//2; r=round(H/2-b*m)-h//2
cx=(c+w/2-1380)/m; cy=(H/2-(r+h/2))/m; print(c,r,w,h,cx,cy-22.3,w/m)
P
read c r w h cx cy wm < loc5.txt; cat loc5.txt
[ "$1" = depth ] && NOPLANT=1 DEPTH=1 TH=3 CAM=$(cam 6000) python3 node_render.py $D $PWD/depth_N5.exr 6000 1 >dep.log 2>&1
TREES=shadow TH=4 CAM=$cx,$cy,$wm,$h python3 node_render.py $D $PWD/la.png $w 10 >la.log 2>&1; TREES=on TH=4 CAM=$cx,$cy,$wm,$((h*2)) python3 node_render.py $D $PWD/lb.png $((w*2)) 10 >lb.log 2>&1; date > loc5.end
