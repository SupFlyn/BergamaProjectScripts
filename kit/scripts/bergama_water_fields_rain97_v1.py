import io,contextlib,json,numpy as np
with contextlib.redirect_stdout(io.StringIO()): exec(open('realmix.py').read().split("\nif __name__=='__main__':\n    T=")[0])
orch=17.6/212.3; mon=lambda v:[int(round(sum(v[3*m:3*m+3]))) for m in range(12)]
def served(): return mon(97*(fieldmix()[0]*(1-orch)+R('Zeytin (Yağlık)')*orch))
need=served()
RN=np.array(RAIN,float); old=net
probe=old([100]*36); print('unit factor net(100mm):',np.round(probe[:3],2), 'rain',RN[:6])
def net(v): v=np.array(v,float); return np.minimum(v,.8*RN)*10     # mm -> m3/ha, all of it used by the crop (no drip losses)
print('need',need); print('rain used',served(), sum(served()))
