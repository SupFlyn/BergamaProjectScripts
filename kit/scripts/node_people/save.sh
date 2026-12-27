R=/mnt/project-files/final_review_2026-12-23/node_people_views/$1; mkdir -p $R/svg; for f in out/sheet_$1/*; do case $f in *_people.png) cp $f $R/;; *) cp $f $R/svg/;; esac; done
python3 -c "
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
Image.open('$R/$1_people.png').convert('RGB').save('$R/$1_people.jpg',quality=92,dpi=(300,300))"; ls -la $R | awk '{print $5,$9}'
