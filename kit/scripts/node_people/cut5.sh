rm -f tile_*.log; python3 mk17.py 30514.8 31424.85 140 > cut_N5.log 2>&1 && echo mk; 
while read n x y s; do echo "$n $x $y -140 $s"; done < tiles5.txt | xargs -P 3 -L 1 bash -c 'python3 run.py $0 $@ > tile_$0.log 2>&1 && echo $0 ok || echo $0 FAIL'
echo END
