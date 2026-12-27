import sys,numpy as np; n,x0,x1,y0,y1,st=sys.argv[1],*[float(v) for v in sys.argv[2:]]; sys.argv=['g',n]; exec(open('/home/user/w/place.py').read().split('out=[]; mod=')[0])
X=np.arange(x0,x1+.01,st); print('       ',*['%6.1f'%x for x in X])
for y in np.arange(y0,y1+.01,st): print('%6.1f '%y,*['%6.2f'%ground(x,y) for x in X])
