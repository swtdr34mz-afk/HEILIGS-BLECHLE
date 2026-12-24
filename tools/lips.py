import ctypes as C,numpy as np,os
D=os.path.dirname(os.path.abspath(__file__));os.system(f'g++ -std=c++17 -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC {D}/lips_c.cpp -o {D}/liblips.so')
L=C.CDLL(D+'/liblips.so');A=np.ctypeslib.ndpointer('f4')
L.aim.argtypes=[C.c_int,C.c_float];L.play.argtypes=[A,C.c_int,A,A,A,A,C.c_float,A,A,C.c_int]
N=['open','zc','peak','q0','qs','cut','zeta','cut2','ql','pm','p0','p1','brass']
TBN=dict(open=34,zc=2.7,peak=11,q0=9,qs=.55,cut=750,zeta=.35,cut2=300,ql=6,pm=6000,p0=1200,p1=9000,brass=7)
TPT=dict(open=46,zc=4.2,peak=12,q0=9,qs=.55,cut=1350,zeta=.35,cut2=300,ql=6,pm=8000,p0=1800,p1=13000,brass=4)
def play(m,ground,lip,breath,loss=None,turb=.1,seed=0):
    n=len(ground);z=lambda x:np.append(x,x[-1]).astype('f4');loss=np.zeros(n) if loss is None else loss;o=np.zeros(n*48,'f4');q=np.zeros(n*48,'f4');L.play(np.array([m[k] for k in N],'f4'),n*48,z(ground),z(lip),z(breath),z(loss),turb,o,q,seed);return o,q
def f0(x,lo=30,hi=1400):
    x=x*np.hanning(len(x));X=np.fft.rfft(x,2*len(x));r=np.fft.irfft(abs(X)**2);a,b=int(48000/hi),int(48000/lo);r=r[:b+2]/(r[0]+1e-20);k=a+r[a:b].argmax()
    for d in(5,4,3,2):
        q=int(round(k/d))
        if q>a+2:
            j=q-2+r[q-2:q+3].argmax()
            if r[j]>.85*r[k]: k=j;break
    d=(r[k-1]-r[k+1])/(2*(r[k-1]-2*r[k]+r[k+1])+1e-20);return 48000/(k+d),r[k]
