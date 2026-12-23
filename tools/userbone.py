"""The trombone that is the goal (recordings stay outside the repo, for comparing only) against ours with the same notes."""
import sys;sys.path[:0]=['/home/claude/work'];import subprocess;from allt import analyse;from phrase import centroid;import numpy as np
from play import *
from lips import f0
LOW,HIGH=50,700
def rec(i): return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f'/home/claude/ref/user/{i}.wav','-f','f32le','-ac','1','-ar','48000','-']),'f4').astype(float)
def env(x,w=240): return np.sqrt(np.convolve(x**2,np.ones(w)/w,'same')+1e-14)
def track(x,hop=240,w=1536):
    """pitch by the main partial's phase-free peak: MIDI every 5 ms"""
    n=(len(x)-w)//hop;o=np.full(n,np.nan)
    for i in range(n):
        s=x[i*hop:i*hop+w]
        if s.std()>.004*abs(x).max():
            a,c=f0(s,60 if LOW>40 else 28,700 if LOW>40 else 360)
            if a>0 and c>.6: o[i]=69+12*np.log2(a/440)
    return o
def notes(i):
    """notes: broken where the level falls in by 6 dB or more or where the pitch settles somewhere else"""
    from scipy.signal import medfilt
    x=rec(i);P=track(x,240,1024 if LOW>100 else 1536 if LOW>40 else 3600);e=20*np.log10(env(x,960))[::240][:len(P)];top=np.percentile(e,95);k=np.round(medfilt(np.nan_to_num(P,nan=0),9));on=e>top-24;n=len(P);cut=[0]
    for j in range(4,n-4):
        w=e[max(0,j-30):j].max(),e[j:j+30].max()
        if e[j]==e[max(0,j-10):j+11].min() and min(w)-e[j]>6: cut.append(j)
    for j in range(8,n-8):
        a,b=np.median(k[j-8:j]),np.median(k[j:j+8])
        if a!=b and a>0 and b>0 and (k[j-6:j]==a).sum()>4 and (k[j:j+6]==b).sum()>4 and min(abs(j-c) for c in cut)>12: cut.append(j)
    cut=sorted(cut)+[n];M=[]
    for a,b in zip(cut,cut[1:]):
        q=np.where(on[a:b])[0]
        if len(q)<16: continue
        a,b=a+q[0],a+q[-1]+1;z=k[a:b];z=z[z>0]
        if len(z)<.4*(b-a): continue
        v,c=np.unique(z,return_counts=True);key=int(v[c.argmax()])
        if c.max()<.35*len(z): continue
        M.append([a*.005+.01,b*.005+.01,key])
    return x,M
def segments(x,M):
    """onset (level crosses -12 dB going up) and end of every note"""
    e=20*np.log10(env(x));S=[]
    for j,(a,b,k) in enumerate(M):
        m=int((a+b)/2*48000);p=np.percentile(e[int(a*48000):int(b*48000)],60);q=m
        lo=int(a*48000)-2400
        while q>max(0,lo) and e[q]>p-12: q-=24
        r=m
        hi=int(b*48000)+2400
        while r<min(len(e)-1,hi) and e[r]>p-12: r+=24
        S.append((q/48000,r/48000,k,p))
    return S
def onset_shape(x,S,T=(.005,.01,.015,.02,.03,.04,.06,.08,.12,.2)):
    L=[];C=[]
    for a,b,k,p in S:
        if b-a<.3: continue
        i=int(a*48000);q=[];c=[]
        for t in T:
            s=x[i+int(t*48000)-360:i+int(t*48000)+360]*np.hanning(720);X=abs(np.fft.rfft(s,2048))**2;fr=np.fft.rfftfreq(2048,1/48000);q.append(20*np.log10(s.std()*1.63+1e-9)-p);c.append((X*fr).sum()/X.sum())
        L.append(q);C.append(np.array(c)/c[-1])
    return np.median(L,0).round(1),np.median(C,0).round(2),np.std(L,0).round(1)
def spec(x,a,b,k,K=24):
    s=x[int(a*48000):int(b*48000)];n=min(len(s),24000);s=s[(len(s)-n)//2:][:n]*np.hanning(n);X=abs(np.fft.rfft(s,65536))**2;fr=np.fft.rfftfreq(65536,1/48000);f_,_=f0(x[int(a*48000):][:9600],max(28,LOW),HIGH);f_=f_ if f_>0 and abs(12*np.log2(f_/(440*2**((k-69)/12))))<.8 else 440*2**((k-69)/12);w=.12*f_;P=np.array([X[abs(fr-f_*h)<w].sum() for h in range(1,K+1)]);r=(fr/f_)%1;z=(fr>100)&(fr<5000);h=(r<.15)|(r>.85);return 10*np.log10(P/P.sum()+1e-9),10*np.log10(X[z&~h].sum()/X[z&h].sum())
if __name__=='__main__':
    import glob
    if len(sys.argv)>1: LOW,HIGH=(150,1300) if sys.argv[1] not in('hrn','tub') else (50,900) if sys.argv[1]=='hrn' else (28,360)
    for i in ([f'{sys.argv[1]}/{n}' for n in range(1,1+len(glob.glob(f'/home/claude/ref/user/{sys.argv[1]}/*.wav')))] if len(sys.argv)>1 else (1,2,3)):
        x,M=notes(i);S=segments(x,M);l,c,d=onset_shape(x,S);print(i,'onset dB',l,'\n   spread',d,'\n   centre',c);gaps=[round(S[j+1][0]-S[j][1],2) for j in range(len(S)-1)];print('  gaps',gaps[:20])
        # endings
        R=[]
        for a,b,k,p in S:
            e=20*np.log10(env(x));m=int(b*48000);t3=m
            while t3>0 and e[t3]<p-3: t3-=24
            t30=m
            while t30<len(e)-1 and e[t30]>p-30 and t30-m<20000: t30+=24
            R.append(((m-t3)/48,(t30-m)/48))
        print('  end: -3..-12 dB ms',np.median([r[0] for r in R]).round(),' -12..-30 dB ms',np.median([r[1] for r in R]).round())
        G={}
        for a,b,k,p in S:
            if b-a>.25: G.setdefault(k,[]).append((*spec(x,a+.08,b-.05,k),p))
        for k in sorted(G): print('  key',k,'n',len(G[k]),'level %.0f'%np.mean([g[2] for g in G[k]]),'noise %.0f'%np.mean([g[1] for g in G[k]]),np.mean([g[0] for g in G[k]],0)[:16].round().astype(int))
def play_same(i,x,S,**k):
    lv=np.array([s[3] for s in S]);top=np.percentile(lv,95);E=[]
    for j,(a,b,key,p) in enumerate(S):
        v=float(np.clip(.50+(p-top)/40,.2,.62));E.append((a+.02,'on',key,v));nx=S[j+1][0] if j+1<len(S) else 1e9;same=j+1<len(S) and S[j+1][2]==key;E.append((min(b-.02,nx-.05) if same else nx+.05 if nx-b<.08 else b-.02,'off',key))
    # the same key twice in a row must be let go first
    F=[]
    for q in E: F.append(q)
    q=dict(inst=TBN,mono=1,room=0,stage=0,sag=0,volume=.1,vib=0,tongue=.5,life=.55,slide=.7);q.update(k);return render(F,len(x)/48000,**q).mean(1).astype(float)
def tidy(S):
    O=[]
    for s in S:
        if O and (s[0]-O[-1][0]<.06 or s[2]==O[-1][2] and s[0]<O[-1][1]-.02): O[-1]=(O[-1][0],max(s[1],O[-1][1]),O[-1][2],O[-1][3]);continue
        if s[1]-s[0]<.09 or s[3]<-35: continue
        O.append(s)
    return O
