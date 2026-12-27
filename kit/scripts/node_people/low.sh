# depth map, small picture and drawn people of a node: bash low.sh N3
. ./env.sh $1; python3 extras.py $1 2>/dev/null | cut -c1-150
NOPLANT=1 DEPTH=1 TH=3 CAM=$(cam 6000) python3 node_render.py $D $PWD/depth_$1.exr 6000 1 >dep.log 2>&1; TREES=on TH=3 CAM=$(cam 2000) python3 node_render.py $D $PWD/w_$1.png 2000 3 >w_$1.log 2>&1
python3 place.py $1; python3 quick.py $1 w_$1.png q_$1.jpg 3 $W0; python3 -c "
from PIL import Image
a=Image.open('q_$1.jpg'); print(a.size); a.resize((2000,int(2000*a.height/a.width))).save('v_$1.jpg',quality=88)"
