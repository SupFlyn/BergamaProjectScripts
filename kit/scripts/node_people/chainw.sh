export WATER=$PWD/wt/river; touch N5.all; bash chain6.sh
cp out/N5_a.png wt/N5_a_old.png; cp out/N5_b.png wt/N5_b_old.png; rm -f N5.done; bash passes.sh N5; date > N5.water
