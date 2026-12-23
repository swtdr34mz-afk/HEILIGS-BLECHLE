exec(open('/tmp/smp.py').read())
LIB={n:pickle.load(open(f'/tmp/sol_{n}.pkl','rb')) for n in('TBN','HRN','TUB','TPT')};IOWA=pickle.load(open('/tmp/iowa_tpt.pkl','rb'))
OCT=np.array([60,110,180,300,480,750,1200,1900,3000,5000,8000.])
def bands(x): X=abs(np.fft.rfft(x*np.hanning(len(x)),1<<17))**2;F=np.fft.rfftfreq(1<<17,1/48000);return np.array([10*np.log10(X[(F>c/1.35)&(F<c*1.35)].sum()+1e-9) for c in OCT])
def eq(y,g): n=len(y);Y=np.fft.rfft(y,n+9600);F=np.fft.rfftfreq(n+9600,1/48000);return np.fft.irfft(Y*10**(np.interp(np.log(np.maximum(F,1)),np.log(OCT),g)/20),n+9600)[:n]
for L_ in list(LIB.values())+[IOWA]:
    for s_ in L_: q_=s_['x'][int(.12*48000):int(min(s_['end'],1.6)*48000)];b_=bands(q_);s_['b']=b_-10*np.log10((q_**2).sum())
def shade(L,k,v):
    """the colour this instrument has at this key and strength: between the recorded layers, evened out over the neighbours"""
    M=[np.average([s['b'] for s in L if s['lay']==l],axis=0,weights=[np.exp(-abs(s['k']-k)/2.2) for s in L if s['lay']==l]) for l in('pp','mf','ff')];return np.array([np.interp(v,(.15,.55,1.),[m[i] for m in M]) for i in range(len(OCT))])
def voice(s,semis,skip,gain):
    """the recording along a pitch curve (semitones) and a loudness curve"""
    r=2**(semis/12);pos=skip*48000+np.cumsum(r);lim=min(s['end']*48000,len(s['x'])-2);a,b=.40*lim,.88*lim;over=pos>b
    if over.any(): q=(pos-b)%(2*(b-a));pos=np.where(over,np.where(q<b-a,b-q,a+(q-(b-a))),pos)
    return np.interp(pos,np.arange(len(s['x'])),s['x'])*gain
def lay(v): return 'pp' if v<.20 else 'mf' if v<.66 else 'ff'   # rather a stronger note made darker than a weak one made brighter: no hiss
def perform(N,L,slide=False,seed=1,breath=1,offs=0,pull=1.,span=15,secs=None):
    """N: (start,end,key,strength,bound to the one before)"""
    rng=np.random.default_rng(seed);T=(secs or max(q[1] for q in N)+1.5);y=np.zeros(int(T*48000));used=[];late=0
    for i,(a,b,k,v,bd) in enumerate(N):
        nx=N[i+1] if i+1<len(N) else None;tied=nx is not None and nx[0]-b<.03;nb=tied and nx[4];bound=bd and i>0;d=b-a
        s=min(L,key=lambda s:abs(s['k']-k)*(2.2 if abs(s['k']-k)<.4 else 3.2)+(0 if s['lay']==lay(v) else 6 if s['lay']=='pp' else 2.2)+(s['name'] in used[-2:])*2.6+max(0,d+.05-s['end'])*.35+s.get('R',False)*1.2+(s.get('vib',False)!=(d>.9))*.8*(s['name'][:3]!='sol'));used.append(s['name'])
        tail=.045 if nb else .16 if not tied else .02;dd=d if nb or not tied else d-(.05+.02*rng.random());n=int((dd+tail)*48000);t=np.arange(n)/48000;P=np.full(n,k-s['k']+rng.normal()*.02+offs);G=np.ones(n)
        if nb and slide:   # the arm leaves early and takes the note along
            way=np.clip((nx[2]-k)*.42,-1.5,1.5)*pull;u=np.clip((t-(dd-.085))/.12,0,1);P+=way*u*u*(3-2*u)
        if bound:
            pr=N[i-1][2]
            if slide: way=np.clip((pr-k)*.40,-1.3,1.3)*pull*(.6+.7*rng.random());P+=way*np.exp(-(t/(.045+.03*rng.random()))**1.6);P+=(.35*np.exp(-t/.022)*np.cos(2*np.pi*27*t))*(1 if rng.random()<.7 else -1)
            else: P+=np.clip((pr-k)*.12,-.5,.5)*np.exp(-(t/.018)**2)
            w=.045 if slide else .026;G*=np.clip(t/w,0,1)**(1.1 if slide else .7)
        if nb: G*=np.where(t>dd-.012,np.clip((dd+tail-.012-t)/ (tail-.0),0,1)**(1.6 if slide else 1),1)
        elif tied: G*=np.clip((dd+tail-t)/(tail+.022),0,1)**1.3
        else: G*=np.where(t>dd,np.exp(-(t-dd)/.040),1)
        G*=1+.09*np.sin(np.pi*np.clip(t/max(dd,.1),0,1));skip=(.075+.035*rng.random()) if bound else 0
        z=voice(s,P,skip,G);e=np.clip((shade(L,k,v)-s['b'])*.85,-24,4);z=eq(z,e);z/=max(1e-3,z[int(.05*48000):max(int(.12*48000),int(dd*48000))].std());z[-240:]*=np.linspace(1,0,240);z*=10**((-span*(1-v)+rng.normal()*.4)/20);p=max(0,int((a+rng.normal()*.004*breath)*48000));z=z[:len(y)-p];y[p:p+len(z)]+=z
    return y
def tune(n,b,start=.2,sw=None):
    t=start;N=[];pb=False;beat=0
    for d,k,v,bd in n:
        if k is not None: N.append((t,t+d*b-(0 if bd else min(.14,.22*d*b)),k,float(np.clip(v*(np.interp(beat,*zip(*sw)) if sw else 1),.1,1)),pb));pb=bool(bd)
        else: pb=False
        t+=d*b;beat+=d
    return N
def dress(y,room,size=.42,stage=.3):
    q=y if y.ndim==2 else np.stack([y,y],1);q=q.astype('f4');q=roomy(q*(.05/q.std()),room=room,size=size,stage=stage);return q*(.11/q[abs(q).max(1)>.02].std())
