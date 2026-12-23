"""ENSEMBLE at full velocity, key by key: loudness as the ear weighs it, and how much of it is shrill (2 to 5 kHz).   python3 ens.py"""
from live import *
exec(open(H+'/ens_parts.py').read())
def weigh(x):
    X=abs(np.fft.rfft(x))**2;F=np.fft.rfftfreq(len(x),1/48000)+1e-3;h=F*F;w=(148693636*h*h/((h+424.36)*np.sqrt((h+11599.29)*(h+544496.41))*(h+148693636))*1.2589)**2;s=(X*w);return 10*np.log10(s.sum()),10*np.log10(s[(F>2000)&(F<5000)].sum()/s.sum())
def key(k,v=1.):
    e=L.mk(48000);[L.bank(e,j,p.ctypes.data,len(p)) for j,p in enumerate(PCM)];L.knob(e,5,.1);[on_part(e,i,k,(q*v,o)) for i,q,o in parts(k)];y=np.zeros((2,96000),'f4');L.run(e,y[0].ctypes.data,y[1].ctypes.data,96000);L.del_(e);return weigh(y.sum(0)[14400:])
if __name__=='__main__':
    R=[(k,*key(k)) for k in range(35,87,2)];m=np.mean([a for k,a,_ in R if 48<=k<=62]);print('key: loudness against the middle (48-62) / share of 2-5 kHz');print('  '.join('%d:%+.1f/%.0f'%(k,a-m,b) for k,a,b in R))
