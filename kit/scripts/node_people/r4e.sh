bash cut4e.sh; . ./env.sh N4; python3 extras.py N4 >/dev/null 2>&1; date > cut4.end
bash cut6.sh > cut6.log 2>&1 &
bash passes.sh N4; TH=3 bash cards.sh N4; date > N4.all
