# close-ups two at a time
N=$1; export D=$PWD/B/$N
one(){ k=$1; q=$(python3 -c "import json;a=json.load(open('cards_$N.json'))['$k'];a[1]+=float('${UP:-4}');print('%f,%f,%f,864'%tuple(a))"); TREES=shadow TH=${TH:-2} CAM=$q python3 node_render.py $D $PWD/out/card_${N}_$k.png 1200 10 > out/card_${N}_$k.log 2>&1; }
export -f one; export N; python3 -c "import json;print('\n'.join(json.load(open('cards_$N.json'))))" | xargs -P 1 -I{} bash -c 'one {}'
