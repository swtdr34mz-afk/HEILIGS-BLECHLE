"""How long every key takes to be in tune and to stand at full strength.   python3 settle.py"""
from live import *
def track(y,f,sr=48000):
    """pitch in cents and level in dB every 5 ms, by the phase of the first overtones"""
    H=240;W=int(min(4800,max(1200,4*sr/f)));w=np.hanning(W);n=(len(y)-W)//H;C=[];t=np.arange(W)/sr;P=np.zeros((n,4),complex)
    for i in range(n):
        s=y[i*H:i*H+W]*w
        for h in range(4): P[i,h]=(s*np.exp(-2j*np.pi*f*(h+1)*t)).sum()*np.exp(-2j*np.pi*f*(h+1)*i*H/sr)
    d=np.angle(P[1:]*np.conj(P[:-1]))/(2*np.pi*H/sr);h=np.arange(1,5);a=np.minimum(abs(P[1:]),abs(P[:-1]))**2;c=1200*np.log2(np.maximum(.5,1+(d/h/f)));c=(c*a).sum(1)/(a.sum(1)+1e-12);l=10*np.log10(a.sum(1)+1e-12);return c,l,W/2/sr*1000
def settle(inst,k,vel=.75,**kw):
    y=live([(.1,1.6,k,vel,False)],inst,1.9,solo=0,knobs={5:0,4:0},**kw);y=y[4800:];f=440*2**((k-69)/12);c,l,m=track(y,f);end=np.median(c[120:240]);full=np.median(l[120:240]);T=np.arange(len(c))*5+m
    off=np.where(abs(c[:160]-end)>12)[0];on=np.where(l>full-20)[0][0];off=off[off>=on];up=T[np.where(l>full-3)[0][0]];return (T[off[-1]] if len(off) else T[on]),up,c[on:on+30:6]-end
if __name__=='__main__':
    bad=0
    for j,n in enumerate(('TPT','TBN','HRN','TUB')):
        R=[(k,*settle(j,k)) for k in range(35,78,3)];print(n,'key: in tune after ms / full after ms');print('  '+'  '.join('%d:%d/%d'%(k,a,b) for k,a,b,_ in R))
        bad+=sum(a>(150 if j==0 else 280) for k,a,b,_ in R)
    print('BAD %d'%bad if bad else 'all in tune in time');sys.exit(bad>0)
