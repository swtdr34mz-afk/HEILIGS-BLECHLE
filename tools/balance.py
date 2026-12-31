"""How loud every key is to the ear, and the table that evens it out (dsp/balance.inc).
The ear: ISO 226 at 70 phon, then the loudness of each critical band to the power .27, added (a low note with twenty overtones is louder
than its level says). Run tools/balance (balance.cpp) first:   python3 balance.py [write] out.raw out.txt [more.raw more.txt]"""
import sys, numpy as np
SR=48000
F=np.array([20,25,31.5,40,50,63,80,100,125,160,200,250,315,400,500,630,800,1000,1250,1600,2000,2500,3150,4000,5000,6300,8000,10000,12500])
af=np.array([.532,.506,.480,.455,.432,.409,.387,.367,.349,.330,.315,.301,.288,.276,.267,.259,.253,.250,.246,.244,.243,.243,.243,.242,.242,.245,.254,.271,.301])
Lu=np.array([-31.6,-27.2,-23,-19.1,-15.9,-13,-10.3,-8.1,-6.2,-4.5,-3.1,-2,-1.1,-.4,0,.3,.5,0,-2.7,-4.1,-1,1.7,2.5,1.2,-2.1,-7.1,-11.2,-10.7,-3.1])
Tf=np.array([78.5,68.7,59.5,51.1,44,37.5,31.5,26.5,22.1,17.9,14.4,11.4,8.6,6.2,4.4,3,2.2,2.4,3.5,1.7,-1.3,-4.2,-6,-5.4,-1.5,6,12.6,13.9,12.3])
def iso(P):
    A=4.47e-3*(10**(.025*P)-1.15)+(.4*10**((Tf+Lu)/10-9))**af; return 10/af*np.log10(A)-Lu+94
W=iso(70.); W=W[F==1000][0]-W
def kw(f):
    f=np.maximum(f,1.); z=np.exp(2j*np.pi*f/SR)
    def bq(b,a): return (b[0]+b[1]/z+b[2]/z**2)/(1+a[0]/z+a[1]/z**2)
    return abs(bq((1.53512485958697,-2.69169618940638,1.19839281085285),(-1.69065929318241,.73248077421585))*bq((1,-2,1),(-1.99004745483398,.99007225036621)))**2
def loud(x):
    n=len(x); X=abs(np.fft.rfft(x*np.hanning(n)))**2/(n*n*.375)*2; f=np.fft.rfftfreq(n,1/SR)
    w=10**(np.interp(np.log10(np.maximum(f,20)),np.log10(F),W)/10); w[f<18]=0
    d=lambda v:10*np.log10(v+1e-12); return d((X*w).sum()),d((X*kw(f)).sum()),d(X.sum())
def zw(x):
    """phon-like. The ear's filters lie at every frequency, not in fixed boxes: the excitation spreads 27 dB per Bark downwards and 12 upwards"""
    n=len(x);X=abs(np.fft.rfft(x*np.hanning(n)))**2/(n*n*.375)*2;f=np.fft.rfftfreq(n,1/SR)
    w=10**(np.interp(np.log10(np.maximum(f,20)),np.log10(F),W)/10);w[f<18]=0
    z=13*np.arctan(.00076*f)+3.5*np.arctan((f/7500)**2);e=np.bincount(np.minimum((z*10).astype(int),239),X*w,240);d=np.arange(-30,81)*.1;K=10**(np.where(d<0,27*d,-12*d)/10)
    return 10/.27*np.log10((np.maximum(np.convolve(e,K)[30:270],1e-9)**.27).sum()*.1)
V=(.2,.4,.6,.8,1.);N=['TRUMPET','TROMBONE','HORN','TUBA','DEEP CHOIR','ENSEMBLE']
def load(files):
    D=np.zeros((6,68,5,8))+np.nan;P=np.zeros((6,68,5))
    for raw,txt in zip(files[::2],files[1::2]):
        a=np.memmap(raw,np.float32,'r')
        for l in open(txt):
            p=l.split()
            if len(p)!=6: continue
            i,k,v,r,s,n=int(p[0]),int(p[1])-24,V.index(round(float(p[2]),1)),int(p[3]),int(p[4]),int(p[5])
            x=np.array(a[s:s+n]);D[i,k,v,r]=zw(x[int(.12*SR):int(1.45*SR)]);P[i,k,v]=max(P[i,k,v],abs(x).max())
    return D,P
def report(D,P):
    m=np.nanmean(D,3)
    for i in range(6):
        if np.isnan(m[i]).all(): continue
        print(f'{N[i]:11s} keys 28 to 88: spread of the keys (loudest - softest, by third) and top - bottom')
        for v in range(5):
            q=m[i,4:65,v];t=[q[j:j+4].mean() for j in range(0,60,4)]
            print(f'   {V[v]}: middle {np.median(q[20:36]):6.1f}  spread {max(t)-min(t):5.1f}  60-84 against 36-52 {m[i,36:61,v].mean()-m[i,12:29,v].mean():6.1f}  neighbours {abs(np.diff(q)).mean():4.1f}  peak {20*np.log10(P[i,4:65,v].max()):6.1f}')
GOAL=(-16,-11,-7,-3,0);GOAL_CHOIR=(-9.4,-6.5,-4.8,-3.1,-1.5)      # the DEEP CHOIR keeps its own, narrower range
def table(D,old=None):
    """what every key needs: even for the ear, with a gentle slope: the bass stands a little behind the melody, the top is a little softer (the last bass notes are more pressure than tone, the highest must not hurt)"""
    m=np.nanmedian(D,3);k=np.arange(24,92);end=-.6*np.clip((54-k)/8,0,1)-.35*np.maximum(0,33-k)-.07*np.maximum(0,k-60)-.07*np.maximum(0,k-72)
    T=np.zeros((6,68,5)) if old is None else old.copy()
    for i in range(6):
        for v in range(5):
            aim=(GOAL_CHOIR if i==4 else GOAL)[v];d=aim+end-m[i,:,v]
            if np.isnan(d).any(): continue
            T[i,:,v]+=d
    T=np.clip(T,-12.5,12.5)
    g=np.array([.12,.2,.36,.2,.12]) if old is None else np.array([.05,.2,.5,.2,.05])
    for i in range(6):      # a key is judged with its neighbours: single hits are players, not faults
        for v in range(5): T[i,:,v]=np.convolve(np.pad(T[i,:,v],2,'edge'),g/g.sum(),'valid')
    return T
def write(T):
    with open('dsp/balance.inc','w') as o:
        o.write('/* written by tools/balance.py: tenths of a dB, sound, key 24 to 91, strength .2 .4 .6 .8 1 */\nstatic const signed char EVEN[6][68][5] = {\n')
        for i in range(6): o.write('{'+','.join('{'+','.join(str(int(round(x*10))) for x in r)+'}' for r in T[i])+'},\n')
        o.write('};\n')
def read():
    import re
    x=re.findall(r'-?\d+',open('dsp/balance.inc').read().split('=',1)[1]);return np.array(x,float).reshape(6,68,5)/10 if len(x)==2040 else np.zeros((6,68,5))
if __name__=='__main__':
    f=[x for x in sys.argv[1:] if x!='write'];D,P=load(f);np.save('/tmp/D.npy',D);np.save('/tmp/P.npy',P);report(D,P)
    if 'write' in sys.argv: o=read();write(table(D,o if o.any() else None))
