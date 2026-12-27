for n in $*; do python3 frame.py $n; (. ./env.sh $n; TOP=1 NOPLANT=1 TH=2 python3 node_render.py $D $PWD/top_$n.png 1880 2 >t_$n.log 2>&1); python3 topgrid.py $n tg_$n.jpg; done
