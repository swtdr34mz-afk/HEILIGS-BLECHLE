"""How far the plugin's colour is from the recordings it is made of (tools/balance.cpp with a step).   python3 colour.py out.raw out.txt
Third columns: 60 110 180 300 480 750 1200 1900 3000 5000 8000 Hz, dB, plugin minus recording, both with the same loudness to the ear."""
import re,sys,subprocess,numpy as np;sys.path.insert(0,'tools');import balance as B
OCT=np.array([60,110,180,300,480,750,1200,1900,3000,5000,8000.]);ED=np.sqrt(OCT[1:]*OCT[:-1]);ED=np.r_[25,ED,12000]
def bands(x):
    X=abs(np.fft.rfft(x*np.hanning(len(x))))**2;f=np.fft.rfftfreq(len(x),1/48000);return np.array([X[(f>=a)&(f<b)].sum() for a,b in zip(ED,ED[1:])])
def notes():
    s=open('dsp/notes.inc').read();O={}
    for i,(X,F) in enumerate((('TPT','tpt'),('TBN','tbn'),('HRN','hrn'),('TUB','tub'))):
        m=re.search(r'N_'+X+r'\[\] = \{(.*?)\}\};',s,re.S).group(1);R=[]
        for r in re.findall(r'\{([-0-9.]+)f,(\d),(\d+),(\d+),([-0-9.]+)f,([-0-9.]+)f',m): R.append((float(r[0]),int(r[1]),int(r[2]),int(r[3])))
        p=subprocess.run(['ffmpeg','-loglevel','error','-i',f'res/notes/{F}.ogg','-f','f32le','-ac','1','-'],capture_output=True).stdout;O[i]=(np.frombuffer(p,'f4'),R)
    return O
if __name__=='__main__':
    a=np.memmap(sys.argv[1],np.float32,'r');N=notes();LIM={0:(52,84),1:(33,72),2:(31,76),3:(28,60)};E={}
    for l in open(sys.argv[2]):
        p=l.split()
        if len(p)!=6: continue
        i,k,v,s=int(p[0]),int(p[1]),float(p[2]),int(p[4])
        if i>3 or not LIM[i][0]<=k<=LIM[i][1] or v not in(.4,.8): continue
        w=1 if v<.5 else 2;x,R=N[i];q=min((r for r in R if r[1]==w),key=lambda r:abs(r[0]-k));y=x[q[2]:q[2]+q[3]];r=2**((k-q[0])/12);n=int(1.3*48000);y=np.interp(5760+np.arange(n)*r,np.arange(len(y)),y);z=np.array(a[s+5760:s+5760+n]);n=min(len(z),n);z,y=z[:n],y[:n]
        d=10*np.log10(bands(z)+1e-9)-10*np.log10(bands(y)+1e-9)-(B.zw(z)-B.zw(y));u=10*np.log10(bands(y)+1e-9);d[u<u.max()-45]=np.nan;E.setdefault((i,v,'low' if k<(LIM[i][0]+LIM[i][1])/2 else 'high'),[]).append(d)
    for k in sorted(E): print(f'{B.N[k[0]]:9s} {k[1]} {k[2]:4s}',' '.join('   . ' if np.isnan(x) else f'{x:5.1f}' for x in np.nanmean(E[k],0)))
