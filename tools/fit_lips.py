"""Set the instrument's parts so that its held tones have the measured colours, soft to loud. python3 fit_lips.py NAME MINUTES"""
import sys,pickle,time,json,os;from lips import *
NAME=sys.argv[1];SET={'TBN':('OTB',(1,3,5),(46,50,53,58,62,67),34),'TPT':('TPT',(1,1,3),(58,62,65,69,72,77),46),'HRN':('HRN',(1,2,3),(46,50,53,58,62,67),29),'TUB':('TUB',(1,2,3),(31,36,41,45,50),22),'FLG':(1,None,(58,62,65,69,73),46),'BTB':(4,None,(38,43,50,57),34),'EUP':(5,None,(45,50,55,60),34),'TBF':(6,None,(36,41,45,50,54),29)}[NAME]
r=pickle.load(open('/home/claude/work/brass.pkl','rb'));K=20
def spec(q): t=q['t'];s=(t>.4)&(t<1.4);P=(abs(q['A'][:,s])**2).mean(1);P=np.append(P,np.full(K,1e-12))[:K];return np.maximum(10*np.log10(P/P.sum()+1e-9),-48)
T={}
if SET[1] is None:   # no recording of its own: the colour sheet of the mixed instrument
    import ctypes as CT;q_=CT.CDLL('/home/claude/work/libsheet.so');q_.sh.argtypes=[CT.c_int,CT.c_float,CT.c_int,np.ctypeslib.ndpointer('f4')]
    for k in SET[2]:
          o_=np.zeros(120,'f4');q_.sh(SET[0],k,0,o_)
          for l in range(3): P_=10**(o_.reshape(3,40)[l,:K]/10);T[k,l]=np.maximum(10*np.log10(P_/P_.sum()+1e-9),-48)
else:
  for k in SET[2]:
      near=sorted({q['key'] for q in r if q['name']==SET[0]},key=lambda a:abs(a-k))[0]
      for l,v in enumerate(SET[1]):
          c=[spec(q) for q in r if q['name']==SET[0] and q['key']==near and q['v']==v] or [spec(q) for q in r if q['name']==SET[0] and q['key']==near]
          T[near,l]=np.mean(c,0)
      if NAME=='TPT': T[near,1]=.5*(T[near,0]+T[near,2])
G_=f'/home/claude/work/goal_{NAME}.json'
if os.path.exists(G_):   # a better goal than the sample library
    q_=json.load(open(G_));A_=sorted({int(a.split(',')[0]) for a in q_});T={}
    for k in SET[2]:
        n=min(A_,key=lambda a:abs(a-k))
        for l in range(3): T[n,l]=np.maximum(np.array(q_[f'{n},{l}']),-48)
keys=sorted({k for k,_ in T})
def finger(key):
    b=(99,)
    for d in range(12):
        for n in range(2,14):
            if n in(7,11,13): continue
            off=abs(SET[3]+12*np.log2(n)-d-key)
            if off<.45: b=min(b,(off*6+d*.35,d,n))
    return b[1],b[2]
BO=dict(zc=(1.5,6),peak=(5,22),q0=(4,18),qs=(.3,.9),cut=(450,2600),zeta=(.06,.45),cut2=(60,1500),ql=(6,30),pm=(2500,14000),brass=(4,60),a=(.72,.95),g1=(.8,2.2),g2=(1.2,3.2),g3=(1.8,6))
names=list(BO);LOG={'zc','peak','q0','cut','zeta','cut2','ql','pm','brass'}
def dec(u): return {n:(lo*(hi/lo)**x if n in LOG else lo+(hi-lo)*x) for (n,(lo,hi)),x in zip(BO.items(),np.clip(u,0,1))}
W=np.array([.7]+[1]*9+[.8,.7,.6,.5,.5,.4,.4,.3,.3,.3])
def run(d,key,g,ms=400,turb=.01):
    m={n:d.get(n,0) for n in N};m['open']=SET[3];dn,n=finger(key);f=440*2**((key-69)/12);t=np.arange(ms);L.aim(n,float(np.clip((n-3)/3,0,1)));return play(m,np.full(ms,SET[3]+0.-dn),np.full(ms,f*(1-(1-d['a'])*min(1,4.5/n))),d['pm']*g*np.minimum(1,t/12.),turb=turb)
HF=np.array([90,180,300,450,650,900,1250,1800,2600,3800,6000.])
def hats(fr):
    x=np.log(np.clip(fr,HF[0],HF[-1]));g=np.log(HF);return np.stack([np.interp(x,g,np.eye(len(HF))[i]) for i in range(len(HF))],-1)
def cost(u,full=False):
    d=dec(u);c=0;rows=[];X=[];Y=[];WW=[]
    for k in keys:
        f=440*2**((k-69)/12);lv=[]
        for l in range(3):
            o,q=run(d,k,d[f'g{l+1}']);s=o[10000:19000]
            if not np.isfinite(s).all() or s.std()<d['pm']*.003: c+=40;lv.append(-99);continue
            ff,cc=f0(s)
            if not ff==ff or ff<=0 or abs(12*np.log2(ff/f))>1.7 or cc<.8: c+=30;lv.append(-99);continue
            at=.045+4/f;n0=int(at*48000);e=20*np.log10(o[n0:n0+int(2.5*48000/f)].std()/s.std()+1e-9);c+=.35*max(0,-5-e)
            S=abs(np.fft.rfft(s*np.hanning(len(s)),32768))**2;fr=np.fft.rfftfreq(32768,1/48000);P=np.array([S[abs(fr-ff*h)<14].sum()+1e-9 for h in range(1,K+1)]);A=np.maximum(10*np.log10(P/P.sum()),-70);X.append(A);Y.append(T[k,l]);WW.append(k);c+=abs(12*np.log2(ff/f)-1)*1.;lv.append(20*np.log10(s.std()));rows.append([k,l,round(12*np.log2(ff/f),2),round(float(e),1)])
        for a,b in((0,1),(1,2)): c+=1.*max(0,3-(lv[b]-lv[a]))+.3*max(0,lv[b]-lv[a]-14)
    c/=len(keys)*3
    if len(X)<8: return (c+20,rows,d,None) if full else c+20
    X=np.array(X);Y=np.array(Y);H=np.stack([hats(440*2**((k-69)/12)*np.arange(1,K+1)) for k in WW]);w=np.where(Y>-46,W,W*.15);g=np.zeros(len(HF))
    for _ in range(3):
        Z=X+H@g;Z-=10*np.log10((10**(Z/10)).sum(1,keepdims=True));E=Y-Z;q=w/(1+abs(E)/4);M=(H*q[...,None]).reshape(-1,len(HF));g+=np.linalg.solve(M.T@H.reshape(-1,len(HF))+np.eye(len(HF))*len(X)*.02,M.T@E.ravel()-g*len(X)*.02)
    Z=X+H@g;Z-=10*np.log10((10**(Z/10)).sum(1,keepdims=True));e=(W*abs(np.maximum(Z,-48)-Y)).sum(1)/W.sum();c+=e.mean()+.02*abs(np.diff(g)).mean()
    if full:
        for r_,z,y,q in zip(rows,Z,Y,e): r_+=[round(float(q),1),z[:12].round().astype(int),y[:12].round().astype(int)]
        d['body']=[float(x) for x in g]
    return (c,rows,d) if full else c
if __name__=='__main__':
    rng=np.random.default_rng(3);n=len(names);U=rng.random((36,n));W0=f'/home/claude/work/fit_{NAME}.json'
    if os.path.exists(W0):   # start from what we have
        o=json.load(open(W0));u0=np.array([np.clip(np.log(o[q]/BO[q][0])/np.log(BO[q][1]/BO[q][0]) if q in LOG else (o[q]-BO[q][0])/(BO[q][1]-BO[q][0]),0,1) for q in names]);U[:26]=np.clip(u0+rng.normal(size=(26,n))*.09,0,1);U[0]=u0
    C_=np.array([cost(u) for u in U]);t0=time.time();g=0
    while time.time()-t0<float(sys.argv[2])*60:
        g+=1
        for i in range(len(U)):
            a,b,c=U[rng.choice(len(U),3,False)];best=U[C_.argmin()];v=U[i]+.6*(best-U[i])*(rng.random()<.6)+.6*(a-b) if rng.random()<.7 else a+.7*(b-c);v=np.where(rng.random(n)<.8,v,U[i]);v=np.where((v<0)|(v>1),rng.random(n),v);q=cost(v)
            if q<C_[i]: U[i]=v;C_[i]=q
    c,rows,d=cost(U[C_.argmin()],True);print(NAME,'generations',g,'cost',round(c,2),{k:float('%.4g'%v) for k,v in d.items() if k!='body'},np.round(d['body'],1));[print('  ',*q) for q in rows];json.dump(d,open(f'/home/claude/work/fit_{NAME}.json','w'))
