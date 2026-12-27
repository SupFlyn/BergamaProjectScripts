# . env.sh N2 : frame of the node
N=$1; export D=$PWD/B/$N; eval $(python3 -c "import json;q=json.load(open('frame_$N.json'));print('export UP=%s HM=%s W0=%s'%(q['UP'],q['H'],q['W']))")
cam(){ python3 -c "print('0,%s,%s,%d'%($UP,$W0,round($1*$HM/$W0)))"; }
