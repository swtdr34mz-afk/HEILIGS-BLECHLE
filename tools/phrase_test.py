"""A real trumpeter's phrase and ours with the same notes (Mihai Sorohan, freesound.org/s/77711, CC BY: only for comparing)."""
import sys;from truth import *
from scipy.signal import medfilt
REF='/home/claude/ref/trumpet.ogg'
def real(): return np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',REF,'-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout,'f4').reshape(-1,2).astype(float)
# start, end, key, level dB, bound
N=[(.005,.155,75,-1.9,1),(.155,.34,74,0,1),(.34,.51,72,-5.4,1),(.51,.68,70,-.1,1),(.68,.835,68,-7.8,1),(.835,1.02,70,-1,1),(1.02,1.08,71,-2.8,1),(1.08,1.31,72,-3.3,1),(1.31,1.375,71,-2.4,1),(1.375,1.49,70,-6.3,1),(1.49,1.60,68,-9.5,1),(1.60,1.86,65,-9,0),(1.95,2.23,70,-1.6,0),(2.28,2.50,68,-2.9,1),(2.50,3.02,65,-5,0)]
def ours(**k):
    E=[]
    for a,b,key,l,bd in N: v=np.clip(.93+l/19.,.1,1);E+=[(a+.2-(.008 if bd else 0),'on',key,v),(b+.2+(.03 if bd else -.01),'off',key)]
    q=dict(inst=0,mono=1,room=0,stage=.0,sag=0,volume=.1,vib=.12,vibHz=5.6,tongue=.55,life=.6);q.update(k);return render(E,3.9,**q)
def third(x):
    x=x.mean(1);S=np.zeros(4097);w=np.hanning(8192)
    for i in range(0,len(x)-8192,2048): S+=np.abs(np.fft.rfft(x[i:i+8192]*w))**2
    f=np.fft.rfftfreq(8192,1/48000);c=250*2**(np.arange(0,17)/3);return c,np.array([10*np.log10(S[(f>=a/1.122)&(f<a*1.122)].mean()+1e-12) for a in c])
if __name__=='__main__':
    a=real()[:int(3.05*48000)];b=ours();c,A=third(a);_,Bb=third(b);d=A-Bb;d-=np.average(d,weights=10**(A/20));print('real - ours dB',dict(zip(c.astype(int),d.round(1))))
    R=dict(room=.12,size=.35,stage=.35);a=np.concatenate([a,np.zeros((24000,2))]);a[:200]*=np.linspace(0,1,200)[:,None];a[int(3.0*48000):int(3.05*48000)]*=np.linspace(1,0,2400)[:len(a[int(3.0*48000):int(3.05*48000)]),None]
    a=roomy(a*.3,**R);b=roomy(b,**R);b*=np.sqrt((a**2).mean()/(b**2).mean());g=np.zeros((14400,2));save(np.concatenate([a,g,b,g,a,g,b]),'V2 1 Trompete - echt, wir, echt, wir')
