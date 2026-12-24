"""The same music from the real recordings (only for comparing, never in the plugin) and from the engine."""
import glob,re,sys,os,subprocess,numpy as np
from play import *
from dissect import load,NN
B='/home/claude/ref/vsco/Brass/';OUT='/home/claude/work/out/';os.makedirs(OUT,exist_ok=True)
DIR={TPT:'Trumpet/sus',HRN:'F Horn/sus',TBN:'Tenor Trombone/sus',TUB:'Tuba/sus'};LIB={};C={}
for i,d in DIR.items():
    for p in glob.glob(B+d+'/*.wav'):
        m=re.search(r'_([A-G]#?)(\d)_v(\d)',p);LIB.setdefault(i,{}).setdefault(NN[m[1]]+12*(int(m[2])+2),{})[int(m[3])]=p
def onset(x): e=np.convolve(np.abs(x),np.ones(240)/240,'same');return max(0,int(np.argmax(e>.06*e.max()))-240)
def real(ev,secs):
    """ev: (time, length, key, strength, instrument, pan)"""
    y=np.zeros((int(secs*48000)+96000,2))
    for t,d,k,v,i,pan in ev:
        q=min(LIB[i],key=lambda a:abs(a-k));vs=sorted(LIB[i][q]);p=LIB[i][q][vs[min(len(vs)-1,int(round((v-.22)/.73*(len(vs)-1))) if v>.22 else 0)]]
        if p not in C: x=load(p);x=x[onset(x):];x[:96]*=np.linspace(0,1,96);C[p]=x/np.sqrt((x[24000:60000]**2).mean())
        x=C[p];r=2**((k-q)/12);n=min(int((d+.12)*48000),int(len(x)/r)-2);z=np.interp(np.arange(n)*r,np.arange(len(x)),x)*10**((-23+22*v)/20);m=int(d*48000);
        if n>m: z[m:]*=np.exp(-np.arange(n-m)/(.03*48000))*np.linspace(1,0,n-m)
        a=int(t*48000);y[a:a+n,0]+=z*np.sqrt(.5*(1-pan));y[a:a+n,1]+=z*np.sqrt(.5*(1+pan))
    return y[:int(secs*48000)]
def ours(ev,secs,**k):
    E=[]
    for t,d,key,v,i,pan in ev: E+=[(t,'on',key,v,dict(inst=i,pan=pan)),(t+d,'off',key,i)]
    return render(E,secs,mono=0,**k)
def bands(x):
    x=x.mean(1);S=np.zeros(4097);w=np.hanning(8192)
    for i in range(0,len(x)-8192,4096): S+=np.abs(np.fft.rfft(x[i:i+8192]*w))**2
    f=np.fft.rfftfreq(8192,1/48000);return np.array([10*np.log10(S[(f>=a)&(f<a*1.587)].sum()+1e-12) for a in 50*1.587**np.arange(0,12)])
def save(y,name,peak=-3):
    y=y/np.abs(y).max()*10**(peak/20);subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','48000','-ac','2','-i','-','-b:a','320k',OUT+name+'.mp3'],input=y.astype('f4').tobytes(),check=True)
    x=y.mean(1);h=np.diff(x,4);e=np.abs(h[:len(h)//48*48]).reshape(-1,48).max(1);print(f'{name}: {len(y)/48000:.0f}s rms {20*np.log10(np.sqrt((y**2).mean())):.1f} corr {np.corrcoef(y.T)[0,1]:.2f}',end=' ')
    from scipy.ndimage import median_filter
    print('ticks',int((e>8*median_filter(e,41)+3e-4).sum()))
# a chorale of our own: trumpet, horn, trombone, tuba
def chorale():
    b=.78;ev=[];t=.2
    P=[(1.9,(67,60,52,36),.55),(.92,(69,60,53,41),.6),(.92,(71,62,55,43),.66),(1.9,(72,64,55,36),.75),(.92,(74,65,58,46),.8),(.92,(72,65,57,41),.72),(2.8,(71,62,55,43),.6),(1.9,(67,60,51,36),.32),(.92,(68,60,53,41),.36),(.92,(67,62,53,43),.4),(1.9,(72,63,55,36),.9),(.92,(74,65,53,46),.94),(.92,(75,67,58,39),.96),(3.8,(76,67,60,36),.97)]
    for d,k,v in P:
        for i,key,pan,l in zip((TPT,HRN,TBN,TUB),k,(-.45,.35,.15,-.1),(0,.012,.006,.0)): ev.append((t+l,d*b*.93,key,v*(1 if i!=TPT else .93),i,pan))
        t+=d*b
    return ev,t+1.6
if __name__=='__main__':
    ev,T=chorale();R=dict(room=.24,size=.42,stage=.5);a=real(ev,T);a=roomy(a*.3/np.abs(a).max(),**R);b=ours(ev,T,**R,volume=.12,vib=.12,tongue=.45)
    A,Bb=bands(a),bands(b);d=Bb-A;d-=np.median(d[2:9]);print('ours - real per band',dict(zip((50*1.587**np.arange(12)).astype(int),d.round(1))))
    for i,n in((TPT,'tpt'),(HRN,'hrn'),(TBN,'tbn'),(TUB,'tub')):
        e=[x for x in ev if x[4]==i];x=real(e,T);y=ours(e,T,room=0,stage=0,volume=.12,sag=0);d=bands(y)-bands(x);print(n,(d-np.median(d[2:8])).round(1),'peak ours',round(float(abs(y).max()/.12),2))
    n=np.zeros((24000,2));k=np.sqrt((a**2).mean()/(b**2).mean());save(np.concatenate([a,n,b*k]),'1 Vergleich - erst echte Aufnahmen dann berechnet')
