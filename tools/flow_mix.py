s=open('/tmp/tpt1.py').read();exec(s[:s.index("def rm(y)")])
from scipy.signal import stft,istft
C=np.array([180,260,380,550,800,1150,1700,2500,3700,5500,8000.])
def third(x):
    X=abs(np.fft.rfft(x))**2;F=np.fft.rfftfreq(len(x),1/48000);b=np.array([10*np.log10(X[(F>c/1.2)&(F<c*1.2)].sum()+1e-9) for c in C]);return b-10*np.log10(X.sum())
old=old[:len(new)];new=new[:len(old)];old=old/old.std();new=new/new.std()
print('Hz    ',C.astype(int));print('first ',third(old).round());print('second',third(new).round())
# the first one follows the second one's pitch, so that both are the same note
from lips import f0
H=480;n=(len(new)-2400)//H;r=np.ones(n)
for i in range(n):
    a,b=new[i*H:i*H+2400],old[i*H:i*H+2400]
    if a.std()>.08 and b.std()>.08:
        u,v=f0(a,200,700)[0],f0(b,200,700)[0]
        if u>0 and v>0 and abs(1200*np.log2(u/v))<45: r[i]=u/v
r=np.interp(np.arange(len(new))/H,np.arange(n)+2.5,np.convolve(np.pad(r,4,'edge'),np.ones(9)/9,'valid'));drift=np.cumsum(r-1);e=np.sqrt(np.convolve(new**2,np.ones(960)/960,'same'));
base=0.
for i in range(0,len(drift)):
    if e[i]<.01 : base=drift[i]
    drift[i]-=base
pos=np.arange(len(new))+drift;eng=np.interp(pos,np.arange(len(old)),old);print('largest shift ms',round(abs(drift).max()/48,1))
W=2048;F,T_,S=stft(new,48000,nperseg=W,noverlap=W-256);_,_,E_=stft(eng,48000,nperseg=W,noverlap=W-256)
lf=np.log2(np.maximum(F,50));we=np.interp(lf,np.log2([50,250,700,1300,2500,5000,9000]),[1.1,1.1,1.05,.85,.55,.35,.2]);ws=np.interp(lf,np.log2([50,250,700,1300,2500,5000,9000]),[.75,.75,.8,.9,1.,1.,1.])
# one tone: the strengths of both, the wave of the recorded one
P=S/(abs(S)+1e-9);M=ws[:,None]*abs(S)+we[:,None]*abs(E_);_,mix=istft(M*P,48000,nperseg=W,noverlap=W-256);mix=mix[:len(new)]
g=np.sqrt(np.convolve(new**2,np.ones(1440)/1440,'same'));gate=np.clip(g/.02,0,1);mix=mix*gate/mix.std();print('mix   ',third(mix).round())
pickle.dump((old,new,mix),open('/tmp/mix.pkl','wb'))
def rm(y): return dress(y,.2,.46)
save(np.concatenate([rm(new),np.zeros((72000,2)),rm(mix)]),'Trompete - erst die edle, dann die Mischung');print('mix starts at %.1f'%(T+1.5))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,ax=plt.subplots(3,1,figsize=(20,16))
for a,q in zip(ax,(old,new,mix)): a.specgram(q/abs(q).max()+1e-9,NFFT=2048,Fs=48000,noverlap=1700,vmin=-140,vmax=-40,cmap='magma');a.set_ylim(0,6000)
plt.tight_layout();plt.savefig('/home/claude/work/t2.png',dpi=46)
