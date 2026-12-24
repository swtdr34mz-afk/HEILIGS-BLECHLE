"""The plugin's player against the approved examples: the same notes, colour, level, transitions.   python3 live.py"""
import os,sys,re,ctypes as ct,numpy as np,soundfile as sf
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);L=ct.CDLL(H+'/libflow.so');v=ct.c_void_p;f=ct.c_float;i=ct.c_int
L.mk.restype=v;L.sag.argtypes=[v,f];L.mk.argtypes=[f];L.del_.argtypes=[v];L.bank.argtypes=[v,i,v,i];L.knob.argtypes=[v,i,f];L.expr.argtypes=[v,f];L.on.argtypes=[v,i,i,f,i];L.off.argtypes=[v,i];L.run.argtypes=[v,v,v,i]
PCM=[np.clip(sf.read(f'{H}/../res/notes/{n}.ogg')[0]*32767,-32768,32767).astype('<i2') for n in('tpt','tbn','hrn','tub')]
def live(N,inst,T,sr=48000,solo=1,knobs=None,block=64,sag=0):
    e=L.mk(sr);[L.bank(e,j,p.ctypes.data,len(p)) for j,p in enumerate(PCM)];[L.knob(e,a,b) for a,b in (knobs or {}).items()]
    if sag: L.sag(e,sag)
    ev=[]
    for j,(a,b,k,vel,bd) in enumerate(N): nb=j+1<len(N) and N[j+1][4];ev+=[(a,1,k,vel),(b+(.03 if nb else 0),0,k,0)]
    y=np.zeros((2,int(T*sr)),'f4');at=0
    for t,o,k,vel in sorted(ev,key=lambda q:(q[0],-q[1]))+[(T,2,0,0)]:
        to=min(int(t*sr),y.shape[1])
        while at<to: c=min(block,to-at);L.run(e,y[0,at:].ctypes.data,y[1,at:].ctypes.data,c);at+=c
        if o==1: L.on(e,inst,k,vel,solo)
        elif o==0: L.off(e,k)
    L.del_(e);return y.sum(0)/2**.5
def notes(fn,a='N=[]',b='T='):
    s=open(fn).read();s=s[s.index(a):];s=s[:s.index('\nT=')];g={};exec(s,g);return g['N'],g['t']
