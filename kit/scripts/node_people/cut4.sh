BLD=bld_n4c.pkl python3 mk17.py 30218.03 31917.78 125 > cut_N4.log 2>&1 && { python3 run.py N4a 30198.167 31960.377 -155 94 > cut_N4a.log 2>&1 & python3 run.py N4b 30237.893 31875.184 -155 94 > cut_N4b.log 2>&1; wait; mkdir -p old4;  GRASS=.4 python3 merge.py N4 N4a N4b >> cut_N4.log 2>&1; python3 species.py B/N4 >> cut_N4.log 2>&1; }
date > cut4.end
