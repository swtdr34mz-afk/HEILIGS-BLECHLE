import sys,glob,re,pickle,subprocess;sys.path[:0]=['/home/claude/heiligs-blechle/tools','/home/claude/work'];import numpy as np
from lips import f0;from truth import save,roomy
from scipy.signal import butter,sosfiltfilt
B='/home/claude/ref/vsco/Brass/'
def rd(p): return np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','1','-ar','48000','-']),'f4').astype(float)
def lib(pat,lo,hi,mind=1.2):
    L=[]
    for p in sorted(glob.glob(B+pat)):
        x=rd(p);e=np.sqrt(np.convolve(x**2,np.ones(240)/240,'same'));t=np.sort(e)[int(.9*len(e))];on=int(np.argmax(e>t*.12));i=on-int(.012*48000);x=x[max(0,i):];e=e[max(0,i):]
        P=[f0(x[int(a*48000):int(a*48000)+4096],lo,hi)[0] for a in np.arange(.15,min(1.2,len(x)/48000-.15),.08)];P=[q for q in P if q>0]
        if len(P)<3: continue
        f=np.median(P);k=69+12*np.log2(f/440);end=np.where(e>t*.35)[0].max()/48000;c=np.fft.rfft(x[7200:7200+16384]*np.hanning(16384));fr=np.fft.rfftfreq(16384,1/48000);cen=(abs(c)**2*fr).sum()/(abs(c)**2).sum()
        rms=x[4800:int(min(end,1.)*48000)].std();L.append(dict(k=k,x=x/rms,end=end,cen=cen/f,name=p.split('/')[-1],sd=np.std(12*np.log2(np.array(P)/f))))
    return L
def note(s,key,dur,skip=0,glide=0,bend=0,rel=.06):
    """the recording itself, moved to the key; glide: seconds in which the pitch comes over from bend semitones away"""
    n=int((dur+rel*3)*48000);t=np.arange(n)/48000;r=2**((key-s['k']+bend*np.exp(-(t/max(glide,1e-3))**2*2)*(glide>0))/12);pos=skip*48000+np.cumsum(r);x=s['x'];lim=s['end']*48000
    # longer than the recording: turn round inside the held part, where nobody hears it
    a,b=.45*lim,.92*lim;over=pos>b;pos=np.where(over,b-abs((pos-b)%(2*(b-a))-0)*1.0 if False else np.where(over,b-((pos-b)%(2*(b-a))),pos),pos);pos=np.where(pos<a-0,np.where(over,2*a-pos,pos),pos)
    y=np.interp(pos,np.arange(len(x)),x);h=int(dur*48000);y[h:]*=np.exp(-np.arange(n-h)/(rel*48000))**1.;y[-480:]*=np.linspace(1,0,480);return y
def play(N,L,bright,slide=True,seed=1):
    """N: (start, end, key, level dB, bound to the one before)"""
    rng=np.random.default_rng(seed);T=max(b for _,b,*_ in N)+1.5;y=np.zeros(int(T*48000));used=[]
    for i,(a,b,k,lv,bound) in enumerate(N):
        c=sorted(L,key=lambda s:abs(s['k']-k)*1.0+abs(np.log2(s["cen"]*440*2**((k-69)/12)/bright))*1.6+(s['name'] in used[-3:])*2.5+max(0,(b-a)-s['end'])*.8+s['sd']*4+rng.random()*.3)[0];used.append(c['name']);prev=N[i-1][2] if i else k
        nxt=i+1<len(N) and N[i+1][4];d=b-a+(.025 if nxt else 0)
        z=note(c,k+rng.normal()*.03,d,skip=.045 if bound else 0,glide=(.055 if slide else .012) if bound else 0,bend=np.clip(prev-k,-2,2)*(.8 if slide else 1) if bound else 0,rel=.022 if nxt else .055)
        if bound: q=int(.03*48000);z[:q]*=np.sin(np.linspace(0,np.pi/2,q))
        z*=10**((lv+rng.normal()*.5)/20);p=int(a*48000);z=z[:len(y)-p];y[p:p+len(z)]+=z
        print('  ',k,c['name'],round(c['k'],2),end=';')
    print();return y
def body(y,x,amt=.8):
    """a broad correction towards the wanted player's body, nothing finer than an octave"""
    C=np.array([110,180,300,480,750,1200,1900,3000,5000,8000.]);F=np.fft.rfftfreq(len(y),1/48000);Y=np.fft.rfft(y);X=np.fft.rfft(x);G=np.fft.rfftfreq(len(x),1/48000);b=lambda P,f:np.array([10*np.log10(P[(f>c/1.45)&(f<c*1.45)].sum()+1e-9) for c in C]);d=b(abs(X)**2,G)-b(abs(Y)**2,F);d-=np.average(d,weights=[1,2,3,3,3,3,2,1,.5,.2]);d=np.clip(d*amt,-10,9);print('  body',d.round(1));return np.fft.irfft(Y*10**(np.interp(np.log(np.maximum(F,1)),np.log(C),d)/20),len(y))
