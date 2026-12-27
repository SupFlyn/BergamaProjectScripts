# both full passes of a node (tree crowns hidden: half size): bash passes.sh N2
. ./env.sh $1; TREES=shadow TH=4 CAM=$(cam 2760) python3 node_render.py $D $PWD/out/$1_a.png 2760 10 > $1_a.log 2>&1; TREES=on TH=4 CAM=$(cam 5520) python3 node_render.py $D $PWD/out/$1_b.png 5520 10 > $1_b.log 2>&1; date > $1.done
