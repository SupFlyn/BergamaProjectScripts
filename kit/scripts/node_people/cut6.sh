rm -f tile_*.log; python3 mk17b.py 30953.26 31148.375 140 > cut_N6.log 2>&1 && echo mk
while read n x y s; do echo "$n $x $y -125 $s"; done < tiles6.txt | xargs -P ${P:-2} -L 1 bash -c 'python3 run.py $0 $@ > tile_$0.log 2>&1 && echo $0 ok || echo $0 FAIL'
GRASS=.4 python3 merge2.py N6 30953.26 31148.375 58.75 94 $(cut -d" " -f1 tiles6.txt) >> cut_N6.log 2>&1; python3 species.py B/N6 >> cut_N6.log 2>&1; date > cut6.end
