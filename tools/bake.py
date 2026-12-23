"""The plugin's notes: every recording cut to what is needed, evened out, one Ogg file per instrument, and dsp/notes.inc (where each note is,
its pitch, its colour, the colour the instrument has at every key and strength). The trumpet gets the approved body of the blown engine here, once,
so the plugin needs no computing for it.   python3 bake.py   (needs the cut recordings in /tmp, see sol_cut.py and iowa_cut.py)"""
import sys,os;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);exec(open(H+'/band.py').read())
import soundfile as sf,play as pl
from scipy.signal import stft,istft
from lips import f0
OUT=H+'/../res/notes';os.makedirs(OUT,exist_ok=True);R=48000;SECS=dict(TPT=2.6,TBN=3.0,HRN=3.0,TUB=3.2)
WARM=np.array([0,0,0,1,1,-.5,-2,-2.5,-3,-4,-5.])      # what the approved trumpet wore
def level(x,end): return x/x[int(.12*R):int(min(end,1.5)*R)].std()
def body(s):
    """the blown trumpet plays the same note, follows the recorded one's pitch, and lends it its body"""
    k=int(round(s['k']));v={'pp':.22,'mf':.55,'ff':.9}[s['lay']];x=level(s['x'],s['end']);T=len(x)/R;e=pl.render([(0,'on',k,v),(min(T,s['end'])-.05,'off',k)],T,inst=0,mono=1,room=0,stage=0,sag=0,volume=.1,vib=0,life=.35,tongue=.5).mean(1).astype(float)
    on=lambda q:int(np.argmax(np.sqrt(np.convolve(q**2,np.ones(240)/240,'same'))>.25*q[int(.2*R):int(1.2*R)].std()));d=on(x)-on(e);e=np.roll(e,d)
    if d>0: e[:d]=0
    e=level(e,s['end']);f=440*2**((k-69)/12);C=480;n=(len(x)-2400)//C;r=np.ones(n)
    for i in range(n):
        a,b=x[i*C:i*C+2400],e[i*C:i*C+2400]
        if a.std()>.2 and b.std()>.2:
            u,w=f0(a,f*.8,f*1.25)[0],f0(b,f*.8,f*1.25)[0]
            if u>0 and w>0 and abs(1200*np.log2(u/w))<90: r[i]=u/w
    r=np.interp(np.arange(len(x))/C,np.arange(n)+2.5,np.convolve(np.pad(r,4,'edge'),np.ones(9)/9,'valid'));e=np.interp(np.cumsum(r)-r[0],np.arange(len(e)),e)
    W=2048;Z=lambda q:stft(q,R,nperseg=W,noverlap=W-256);F,_,S=Z(x);_,_,E=Z(e);lf=np.log2(np.maximum(F,50));X=np.log2([50,250,700,1300,2500,5000,9000]);we=np.interp(lf,X,[1.1,1.1,1.05,.85,.55,.35,.2]);ws=np.interp(lf,X,[.75,.75,.8,.9,1,1,1])
    _,m=istft((ws[:,None]*abs(S)+we[:,None]*abs(E))*S/(abs(S)+1e-9),R,nperseg=W,noverlap=W-256);m=m[:len(x)];g=np.sqrt(np.convolve(x**2,np.ones(480)/480,'same'));return m*np.clip(g/.03,0,1)
A=dict(TPT=[s for s in IOWA if not s.get('vib')],TBN=LIB['TBN'],HRN=LIB['HRN'],TUB=LIB['TUB']);inc=['/* written by tools/bake.py */','struct Note { float k; int lay, start, len; float end, gain, b[11]; };','struct Shade { float v[3][11]; };'];tot=0
for n,L in A.items():
    L=[dict(s) for s in L if not s.get('R')];L.sort(key=lambda s:(s['k'],s['lay']));parts=[];at=0;rows=[]
    for s in L:
        if n=='TPT':
            c=dict(s);x=eq(s['x'],WARM);c['x']=x;x=body(c)
        else: x=s['x']
        end=min(s['end'],SECS[n]);m=int((end+.02)*R);m=min(m,len(x));x=level(x,end)[:m].copy();x[-960:]*=np.linspace(1,0,960)
        q=x[int(.12*R):int(min(end,1.6)*R)];s['b']=bands(q)-10*np.log10((q**2).sum());pk=abs(x).max();rows.append((s['k'],('pp','mf','ff').index(s['lay']),at,m,end,pk/.9,*s['b']));parts+=[x/pk*.9,np.zeros(1024)];at+=m+1024
    y=np.concatenate(parts).astype('f4');fn=f'{OUT}/{n.lower()}.ogg'
    with sf.SoundFile(fn,'w',R,1,format='OGG',subtype='VORBIS',compression_level=.35) as f:
        for i in range(0,len(y),R): f.write(y[i:i+R])
    z,_=sf.read(fn);err=10*np.log10(((z[:len(y)]-y)**2).mean()/(y**2).mean());sz=os.path.getsize(fn);tot+=sz;print(n,len(L),'notes %.0f s %.1f MB coding noise %.1f dB, same length %s'%(len(y)/R,sz/1e6,err,len(z)==len(y)),flush=True)
    inc.append('static const Note N_%s[] = {'%n+',\n'.join('{%.3ff,%d,%d,%d,%.3ff,%.4ff,{%s}}'%(*r[:6],','.join('%.1ff'%b for b in r[6:])) for r in rows)+'};')
    lo,hi=int(min(s['k'] for s in L))-3,int(max(s['k'] for s in L))+4;M=[]
    for k in range(lo,hi+1): M.append('{{'+','.join('{'+','.join('%.1ff'%z for z in np.average([s['b'] for s in L if s['lay']==l],axis=0,weights=[np.exp(-abs(s['k']-k)/2.2) for s in L if s['lay']==l]))+'}' for l in('pp','mf','ff'))+'}}')
    inc.append('static const Shade S_%s[] = {'%n+',\n'.join(M)+'};\nconstexpr int LO_%s = %d, HI_%s = %d;'%(n,lo,n,hi))
open(H+'/../dsp/notes.inc','w').write('\n'.join(inc)+'\n');print('%.1f MB'%(tot/1e6))
