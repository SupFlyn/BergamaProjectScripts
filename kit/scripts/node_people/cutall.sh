# wide blocks of all nodes, two square cuts each
while read n cx cy ax ay bx by d; do
  echo "$n $(date +%T)"; python3 mk.py $cx $cy 125 > cut_$n.log 2>&1 && { (python3 run.py ${n}a $ax $ay $d 94 > cut_${n}a.log 2>&1) & (python3 run.py ${n}b $bx $by $d 94 > cut_${n}b.log 2>&1) & wait; GRASS=.4 python3 merge.py $n ${n}a ${n}b >> cut_$n.log 2>&1; python3 species.py B/$n >> cut_$n.log 2>&1; echo "$n done $(date +%T)"; }
done <<'L'
N2 29872 32293 29845.04 32331.5 29898.96 32254.5 -145
N3 30008 32198 29991.93 32242.17 30024.07 32153.83 -160
N4 30210 31935 30190.14 31977.60 30229.86 31892.40 -155
N5 30505.8 31417.3 30475.59 31453.30 30536.01 31381.30 -140
N6 30960 31158 30921.50 31184.96 30998.50 31131.04 -125
L
