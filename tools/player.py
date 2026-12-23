import ctypes as C,numpy as np,os,json
D=os.path.dirname(os.path.abspath(__file__));assert not os.system(f'g++ -std=c++17 -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC {D}/player_c.cpp -o {D}/libplayer.so')
L=C.CDLL(D+'/libplayer.so');A=np.ctypeslib.ndpointer('f4');f=C.c_float;i=C.c_int;L.blow.argtypes=[A,C.c_void_p,A,i,A,i,A,A,i,f];L.steady.argtypes=[A,i,f,f,C.POINTER(f)];L.steady.restype=f
N=['open','zc','peak','q0','qs','cut','zeta','cut2','ql','pm','p0','p1','brass'];OPEN=dict(TPT=46,HRN=29,TBN=34,TUB=22);W='/home/claude/work/'
BAND=np.array([90,180,300,450,650,900,1250,1800,2600,3800,6000.]);BQ=1.6
def peak(fr,f,db,q,sr=48000):
    A_=10**(db/40);w=2*np.pi*f/sr;al=np.sin(w)/2/q;c=np.cos(w);z=np.exp(-2j*np.pi*fr/sr);return 20*np.log10(abs((1+al*A_-2*c*z+(1-al*A_)*z*z)/(1+al/A_-2*c*z+(1-al/A_)*z*z)))
def bells(g):
    """bell gains whose sum follows the wanted curve"""
    fr=np.geomspace(60,9000,120);t=np.interp(np.log(fr),np.log(BAND),g);x=np.array(g)*.6
    for _ in range(12):
        y=sum(peak(fr,b,a,BQ) for b,a in zip(BAND,x));J=np.stack([peak(fr,b,1.,BQ) for b in BAND],1);x=x+.8*np.linalg.solve(J.T@J+np.eye(11)*.3,J.T@(t-y))
    return x
def kind(d,open,slide=0,heavy=1.,gain=1.,body=None):
    g=bells(np.array(d['body'] if body is None else body)-np.mean(d['body']));return np.array([dict(d,open=open).get(n,0) for n in N]+[d['a'],d['g1'],d['g2'],d['g3'],gain,slide,heavy]+list(g),'f4')
def table(K,lo,hi):
    T=np.ones((128,8),'f4');bad=[]
    for key in range(lo,hi+1):
        for j in range(4):
            o=T[key,j-1] if j else (T[key-1,0] if key>lo else 1.);s0=o
            for _ in range(7):
                l=f();p=L.steady(K,key,j/3,float(o),l);e=p-key
                if p<0 or abs(e)>2: break
                o+=e*.8
                if abs(e)<.004: break
            if p<0 or abs(e)>.1 or abs(o-s0)>.8: bad.append((key,j,round(float(e),2)));o=s0;l=f(float(T[key-1,4+j]))
            T[key,j]=o;T[key,4+j]=l.value
    B={(a,b) for a,b,_ in bad}
    for j in range(4):
        ok=[k for k in range(lo,hi+1) if (k,j) not in B]
        for k in range(lo,hi+1):
            if (k,j) in B: T[k,[j,4+j]]=T[min(ok,key=lambda a:abs(a-k)),[j,4+j]]
    T[:lo]=T[lo];T[hi+1:]=T[hi];return T,bad
def blow(K,T,ev,secs,seed=1,tongue=.6,slide=.5,life=.5,vib=.2,vibHz=5,sr=48000):
    n=int(secs*sr);o=np.zeros(n,'f4');tr=np.zeros((n//48+2)*6,'f4');E=np.array([(t,k,a,v) for t,k,a,v in ev],'f4').ravel();L.blow(K,T.ctypes.data if T is not None else None,E,len(ev),np.array([tongue,slide,life,vib,vibHz],'f4'),n,o,tr,seed,sr);return o,tr.reshape(-1,6)
