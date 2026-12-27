for n in N2 N3 N4 N5 N6; do while [ ! -e go_$n ]; do sleep 3; done; . ./env.sh $n; bash passes.sh $n; TH=4 bash cards.sh $n; date > $n.all; done
