"""Take real brass recordings apart (VSCO 2 CE, CC0): overtones over time, pitch, the rest. python3 dissect.py VSCO/Brass OUT.pkl"""
import sys,glob,re,os,pickle,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from multiprocessing import Pool
SR=48000;K=128
NN={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
def load(p):
    x,sr=sf.read(p,always_2d=True);x=x.mean(1)
    if sr!=SR: g=np.gcd(sr,SR);x=resample_poly(x,SR//g,sr//g)
    return x
def f0of(x,lo,hi):
    n=len(x);X=np.fft.rfft(x*np.hanning(n),2*n);r=np.fft.irfft(abs(X)**2);a,b=int(SR/hi),int(SR/lo)+2;r=r[a:b]/r[0];i=int(np.clip(r.argmax(),1,len(r)-2));d=(r[i-1]-r[i+1])/(2*(r[i-1]-2*r[i]+r[i+1])+1e-12);return SR/(a+i+d),r[i]
def smooth(x,n): w=np.hanning(n+2)[1:-1];w/=w.sum();return np.convolve(np.pad(x,(n//2,n-1-n//2),'edge'),w,'valid')
def take(a,x=None):
    p,name=a;m=re.search(r'_([A-G]#?)(\d)(?:_v(\d))?',os.path.basename(p))
    if not m: return None
    try:
        x=load(p) if x is None else x;e=smooth(np.abs(x),480);on=int(np.argmax(e>.06*e.max()));x0=x[max(0,on-3600):on+SR*5];pre=min(on,3600)
        mid=x0[pre+int(.35*SR):pre+int(1.0*SR)]
        if len(mid)<8000: mid=x0[pre+2000:pre+12000]
        best=None
        for o in(2,):
            key=NN[m[1]]+12*(int(m[2])+o);n=440*2**((key-69)/12);f,r=f0of(mid,n*.955,n*1.045)
            r*=1.0;
            if best is None or r>best[2]+.04: best=(key,f,r)
        key,F,_=best
        # pitch over time: phases of the lowest strong overtones, then warp time so that the pitch stands still
        t=np.arange(len(x0));ph=2*np.pi*F*t/SR
        for it in range(3):
            win=max(int((4 if it else 3)*SR/F),256);acc=0;den=1e-12
            for k in range(1,7):
                z=x0*np.exp(-1j*k*ph);z=smooth(z.real,win)+1j*smooth(z.imag,win);d=np.angle(z[1:]*np.conj(z[:-1]));w=np.abs(z[1:])**2;acc=acc+w*d/k;den=den+w
            df=smooth(np.append(acc/den,0),win);ph=ph+np.cumsum(np.clip(df,-.12*2*np.pi*F/SR,.12*2*np.pi*F/SR))
        hz=np.gradient(ph)*SR/(2*np.pi)
        P=256 if F>90 else 512;cyc=ph/(2*np.pi);N=int(cyc[-1])-1;P=max(P,int(2**np.ceil(np.log2(SR/F))));y=np.interp(np.arange(0,N*P)/P,cyc,x0);tt=np.interp(np.arange(N),cyc,t)/SR-pre/SR
        W=4 if F>220 or 'S' not in name[3:] else 2;h=np.hanning(W*P+1)[:-1];nk=min(K,int(20000/F));A=np.zeros((nk,N-W),complex);R=np.zeros((nk,N-W),'f4')
        for i in range(N-W):
            S=np.fft.rfft(y[i*P:(i+W)*P]*h)/(W*P/4);A[:,i]=S[W:W*(nk+1):W];R[:,i]=abs(S[W+W//2:W*(nk+1)+W//2:W])
        return dict(name=name,file=os.path.basename(p),key=key,v=int(m[3] or 1),F=F,t=tt[:N-W]+W/2/F,A=A,R=R,W=W,hz=np.interp(tt[:N-W]+W/2/F+pre/SR,t/SR,hz))
    except Exception as ex: print('skip',p,ex);return None
SETS={'TPT':'Trumpet/sus','TPV':'Trumpet/susvib','TPH':'Trumpet/harmonM-sus','TPS':'Trumpet/straightM-sus','HRN':'F Horn/sus','HRM':'F Horn/mute','TBN':'Tenor Trombone/sus','TBV':'Tenor Trombone/vib','OTB':'OldTrombone/Sustain','TUB':'Tuba/sus'}
# the beginnings: short notes, and the sustained ones once more with a short window (name ends in S)
SHORT={'TPTS':['Trumpet/stac','Trumpet/sus'],'HRNS':['F Horn/stac','F Horn/sus'],'TBNS':['Tenor Trombone/stac','Tenor Trombone/sus'],'TUBS':['Tuba/stac','Tuba/sus']}
if __name__=='__main__':
    b=sys.argv[1];jobs=[(p,n) for n,d in SETS.items() for p in sorted(glob.glob(f'{b}/{d}/*.wav')) if n!='OTB' or p.endswith('_1.wav')]
    if len(sys.argv)>3: jobs=[(p,n) for n,d in SHORT.items() for q in d for p in sorted(glob.glob(f'{b}/{q}/*.wav'))]
    with Pool(2) as pool: r=[q for q in pool.imap(take,jobs) if q]
    pickle.dump(r,open(sys.argv[2],'wb'));print(len(jobs),len(r))
