exec(open('/tmp/flow.py').read())
import play as pl
from scipy.signal import stft,istft
from lips import f0
N=[];t=.2
for k,v in((46,.55),(50,.58),(53,.62),(58,.68),(48,.5)): N.append((t,t+.8,k,v,False));t+=1.05
t+=.4;t1=t
for i,k in enumerate((46,48,50,51,53,55,57,58,57,55,53,50)): N.append((t,t+.36,k,.52+.012*min(i,8),i>0));t+=.36
N[-1]=(N[-1][0],N[-1][1]+.7,)+N[-1][2:];t+=1.3;t2=t;M=[(.9,53,.55,0),(.5,57,.58,1),(.5,60,.62,1),(1.4,62,.70,1),(.5,60,.6,0),(.5,58,.58,1),(.9,57,.58,1),(.5,55,.52,0),(.5,57,.55,1),(2.,53,.5,1)]
for i,(d,k,v,b) in enumerate(M): N.append((t,t+d-(0 if i+1<len(M) and M[i+1][3] else .10),k,v,bool(b)));t+=d
T=t+1.2;print('bound from %.1f, melody from %.1f, length %.1f'%(t1,t2,T));E=[]
for i,(a,b,k,v,bd) in enumerate(N): nb=i+1<len(N) and N[i+1][4];E+=[(a,'on',k,v),(b+(.05 if nb else 0),'off',k)]
old=pl.render(E,T,inst=3,mono=1,room=0,stage=0,sag=0,volume=.1,vib=.05,vibHz=4.8,tongue=.5,life=.55,slide=.5).mean(1).astype(float)
new=flow(N,LIB['TBN'],3,None,lapse=.036,secs=T,slide=True);print('in step',np.round(Q,2))
C=np.array([70,100,140,200,290,420,600,850,1200,1700,2500,3700,5500.])
def third(x): X=abs(np.fft.rfft(x))**2;F=np.fft.rfftfreq(len(x),1/48000);b=np.array([10*np.log10(X[(F>c/1.2)&(F<c*1.2)].sum()+1e-9) for c in C]);return b-10*np.log10(X.sum())
n_=min(len(old),len(new));old=old[:n_]/old.std();new=new[:n_]/new.std();print('Hz      ',C.astype(int));print('computed',third(old).round());print('recorded',third(new).round())
H=480;n=(n_-3600)//H;r=np.ones(n)
for i in range(n):
    a,b=new[i*H:i*H+3600],old[i*H:i*H+3600]
    if a.std()>.08 and b.std()>.08:
        u,v=f0(a,80,420)[0],f0(b,80,420)[0]
        if u>0 and v>0 and abs(1200*np.log2(u/v))<750: r[i]=u/v
r=np.interp(np.arange(n_)/H,np.arange(n)+3.75,np.convolve(np.pad(r,1,'edge'),[.25,.5,.25],'valid'));drift=np.cumsum(r-1);e=np.sqrt(np.convolve(new**2,np.ones(960)/960,'same'));base=0.
for i in range(n_):
    if e[i]<.01: base=drift[i]
    drift[i]-=base
eng=np.interp(np.arange(n_)+drift,np.arange(n_),old);W=3072;Z=lambda x:stft(x,48000,nperseg=W,noverlap=W-256);F,_,S=Z(new);_,_,E_=Z(eng);lf=np.log2(np.maximum(F,30));X=np.log2([55,110,450,800,1500,3000,6000])
we=np.interp(lf,X,[.1,1.1,1.05,.85,.5,.25,.12]);ws=np.interp(lf,X,[.75,.75,.8,.9,1.,1.,1.]);_,mix=istft((ws[:,None]*abs(S)+we[:,None]*abs(E_))*S/(abs(S)+1e-9),48000,nperseg=W,noverlap=W-256);mix=mix[:n_]
g=np.sqrt(np.convolve(new**2,np.ones(1440)/1440,'same'));mix=mix*np.clip(g/.02,0,1)/mix.std();print('mix     ',third(mix).round())
def rm(y): return dress(y,.17,.44)
save(np.concatenate([rm(old),np.zeros((72000,2)),rm(mix)]),'Posaune - erst vorher, dann die Mischung');print('after starts at %.1f'%(T+1.5))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,ax=plt.subplots(3,1,figsize=(20,16))
for a,q in zip(ax,(old,new,mix)): a.specgram(q/abs(q).max()+1e-9,NFFT=3072,Fs=48000,noverlap=2600,vmin=-140,vmax=-40,cmap='magma');a.set_ylim(0,3500)
plt.tight_layout();plt.savefig('/home/claude/work/t3.png',dpi=46)
e=20*np.log10(np.sqrt(np.convolve(mix**2,np.ones(720)/720,'same'))+1e-6);print('level per note',[round(float(np.median(e[int((a+.1)*48000):int((b-.05)*48000)])),1) for a,b,*_ in N])
def follow(q): 
    o=[]
    for a,b,k,v,bd in N:
        if bd:
            for d in(.03,.06,.10): 
                x=q[int((a+d)*48000)-1200:int((a+d)*48000)+2400];f=440*2**((k-69)/12);p=440*2**((N[[z[0] for z in N].index(a)-1][2]-69)/12);w=np.hanning(len(x));en=lambda h:sum(abs((x*w*np.exp(-2j*np.pi*h*j*np.arange(len(x))/48000)).sum())**2 for j in(1,2,3,5));o.append((d,10*np.log10(en(f)/en(p))))
    return {d:round(float(np.median([v for u,v in o if u==d])),1) for d in(.03,.06,.10)}
print('new note over old one, dB after 30/60/100 ms: recorded',follow(new),'mix',follow(mix))
