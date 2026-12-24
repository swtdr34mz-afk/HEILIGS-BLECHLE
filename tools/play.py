"""Play the engine from Python: events = (seconds, 'on'|'off'|'set', ...)"""
import ctypes as C,numpy as np,os
L=C.CDLL(os.path.dirname(os.path.abspath(__file__))+'/libbrass.so');L.mk.restype=C.c_void_p;f=C.c_float;i=C.c_int;v=C.c_void_p
L.st.argtypes=[v,i,f];L.on.argtypes=[v,i,f,i,f,f,f,f];L.off.argtypes=[v,i,i];L.run.argtypes=[v,v,v,i];L.del_=getattr(L,'del');L.del_.argtypes=[v]
P=dict(inst=0,mute=1,metal=2,tongue=3,vib=4,vibHz=5,life=6,air=7,slide=8,room=9,size=10,volume=11,mono=12,expr=13,push=14,bend=15,clean=16,sag=17,stage=18,choir=19,knock=20)
TPT,FLG,HRN,TBN,BTB,EUP,TUB,CTB=range(8)
def render(ev,secs,**k):
    e=L.mk();[L.st(e,P[a],float(b)) for a,b in k.items()];out=np.zeros((2,int(secs*48000)),'f4');at=0
    def go(n):
        nonlocal at
        while at<n: c=min(4096,n-at);L.run(e,out[0,at:].ctypes.data,out[1,at:].ctypes.data,c);at+=c
    for x in sorted(ev,key=lambda x:(x[0],x[1]!='set',x[1]!='on')):
        go(min(int(x[0]*48000),out.shape[1]))
        if x[1]=='on': q=dict(inst=-1,det=0,late=0,pan=0,g=1);q.update(x[4] if len(x)>4 else {});L.on(e,x[2],x[3],q['inst'],q['det'],q['late'],q['pan'],q['g'])
        elif x[1]=='off': L.off(e,x[2],x[3] if len(x)>3 else -1)
        else: L.st(e,P[x[2]],float(x[3]))
    go(out.shape[1]);L.del_(e);return out.T.copy()
L.roomy.argtypes=[v,v,v,i]
def roomy(y,**k):
    e=L.mk();[L.st(e,P[a],float(b)) for a,b in k.items()];y=np.ascontiguousarray(y.T,'f4');L.roomy(e,y[0].ctypes.data,y[1].ctypes.data,y.shape[1]);L.del_(e);return y.T.copy()
