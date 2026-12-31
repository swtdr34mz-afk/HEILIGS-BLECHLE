"""How warm every key is: the level under about 260 Hz, of the fundamental and of the octave, against the loudness to the ear.   python3 warm.py out.raw out.txt [strength]
A jump from one key to the next is what the owner hears as a split."""
import sys,numpy as np;sys.path.insert(0,'tools');import balance as B
def warm(x,k):
    n=len(x);X=abs(np.fft.rfft(x*np.hanning(n)))**2/(n*n*.375)*2;f=np.fft.rfftfreq(n,1/48000);f0=440*2**((k-69)/12);P=lambda a,b:10*np.log10(X[(f>=a)&(f<b)].sum()+1e-12);L=B.zw(x)
    soft=10*np.log10((X/(1+(f/260)**4)).sum()+1e-12)      # (a soft edge: no key falls out of it all at once)
    return [soft-L]+[P(h*f0*.96,h*f0*1.04)-L for h in(1,2,3,4)]+[P(1500,9000)-L]
def table(raw,txt,strengths):
    a=np.memmap(raw,np.float32,'r');D={}
    for l in open(txt):
        p=l.split()
        if len(p)==6 and float(p[2]) in strengths: s=int(p[4]);D.setdefault((int(p[0]),int(p[1])),[]).append(warm(np.array(a[s+9600:s+69600]),int(p[1])))
    return {k:(np.mean(v,0),np.std(v,0)) for k,v in D.items()}
if __name__=='__main__':
    D=table(sys.argv[1],sys.argv[2],[float(x) for x in sys.argv[3:]] or [.6])
    for i in sorted({k[0] for k in D}):
        ks=sorted(k[1] for k in D if k[0]==i);m=np.array([D[i,k][0] for k in ks]);sd=np.array([D[i,k][1][0] for k in ks]);d=np.diff(m[:,0]);print(f'\n{B.N[i]}: biggest steps of warmth',[(ks[j],ks[j+1],round(float(d[j]),1)) for j in np.argsort(-abs(d))[:7]],'| same key varies',sd.mean().round(1))
        for j,k in enumerate(ks):
            if 30<=k<=76: print(k,' '.join(f'{x:6.1f}' for x in m[j]),end=' | ' if (j%3) else '\n')
