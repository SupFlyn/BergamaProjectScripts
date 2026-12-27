import sys; n=sys.argv[1]; pts=eval(sys.argv[2]); sys.argv=['g',n]; exec(open('/home/user/w/place.py').read().split('out=[]; mod=')[0])
print(*['%s %.2f'%(p,ground(*p)) for p in pts],sep=' | ')
