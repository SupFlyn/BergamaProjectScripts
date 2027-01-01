# cuts of the three nodes from the newest data: bash cutnew.sh N1|N5|N6
E_=/home/user/h2/Downloads/Bergama/cached/edge_blocks
case $1 in
N1) python3 mk17b.py 29747.1 32631.3 125 > cut_N1.log 2>&1; printf 'N1a 29720.10 32663.47 84\nN1b 29774.10 32599.13 84\n' > t_N1.txt; D=-140;;
N5) python3 mk17b.py 30514.8 31424.85 140 > cut_N5.log 2>&1; cp tiles5.txt t_N5.txt; D=-140;;
N6) python3 mk17b.py 30953.26 31148.375 140 > cut_N6.log 2>&1; cp tiles6.txt t_N6.txt; D=-125;;
esac
while read n x y s; do echo "$n $x $y $D $s"; done < t_$1.txt | xargs -P 2 -L 1 bash -c 'python3 run.py $0 $@ > tile_$0.log 2>&1 && echo $0 ok || echo $0 FAIL'
case $1 in
N1) GRASS=.4 python3 merge.py N1 N1a N1b | tail -1;;
N5) GRASS=.4 python3 merge2.py N5 30514.8 31424.85 58.75 94 $(cut -d" " -f1 t_N5.txt) | tail -1;;
N6) GRASS=.4 python3 merge2.py N6 30953.26 31148.375 58.75 94 $(cut -d" " -f1 t_N6.txt) | tail -1;;
esac
python3 species.py B/$1 > sp_$1.log; echo "$1 cut $(date +%T)"
