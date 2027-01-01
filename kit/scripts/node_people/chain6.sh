while [ ! -e N5.all ]; do sleep 2; done
. ./env.sh N6; NOPLANT=1 DEPTH=1 TH=4 CAM=$(cam 6000) python3 node_render.py $D $PWD/depth_N6.exr 6000 1 >dep.log 2>&1
python3 place.py N6 > place_N6.log 2>&1; python3 pts.py N6 > pts_N6.log 2>&1
bash passes.sh N6; python3 post6.py > post6.log 2>&1; UP=-22.8 bash cards.sh N6; date > N6.all
