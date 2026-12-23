exec(open('/tmp/band.py').read())
def smo(u): u=np.clip(u,0,1);return u*u*(3-2*u)
def flow(N,L,seed=1,warm=None,lapse=.034,secs=None,span=13,slide=False,even=False):
    """bound notes are ONE breath (learned from PUSTEKUCHEN): one pitch curve through the whole phrase, every recording enters in step with the wave that is already sounding"""
    rng=np.random.default_rng(seed);T=secs or max(q[1] for q in N)+1.5;y=np.zeros(int(T*48000));used=[];P=[];
    for q in N:
        if q[4] and P: P[-1].append(q)
        else: P.append([q])
    for ph in P:
        a0=ph[0][0]+rng.normal()*.004;e0=ph[-1][1];tail=.16;n=int((e0-a0+tail)*48000);t=np.arange(n)/48000;K=np.full(n,float(ph[0][2]));D=np.ones(n)
        for u,v in zip(ph,ph[1:]):
            at=v[0]-a0;w=(.018+.0011*abs(v[2]-u[2]))*(.8+.5*rng.random())*(3.2 if slide else 1);K+=(v[2]-u[2])*smo((t-at+w*.5)/w);K+=0 if not slide else .28*np.exp(-np.clip(t-at-.012,0,9)/.024)*np.cos(2*np.pi*27*(t-at-.012))*(t>at+.012)*(1 if rng.random()<.7 else -1);d=(.16+.030*min(9,abs(v[2]-u[2])))*(.7+.6*rng.random());d=d if not slide else .62+.16*rng.random();D*=1-d*np.exp(-((t-at)/((.014 if not slide else .021)+.004*rng.random()))**2)
        # nobody holds a pitch or a breath perfectly still between two recordings either
        dr=np.interp(t,np.arange(0,t[-1]+.4,.22),rng.normal(size=len(np.arange(0,t[-1]+.4,.22))));K+=.025*dr
        mix=np.zeros(n);W=np.zeros(n)
        for i,(a,b,k,v,_) in enumerate(ph):
            a-=a0;b-=a0;last=i==len(ph)-1;lp=lapse*(.8+.5*rng.random());s0=max(0,a-lp) if i else 0;s1=min(n/48000,b+(lapse*1.3 if not last else tail));i0,i1=int(s0*48000),int(s1*48000);d=b-a
            s=min(L,key=lambda s:abs(s['k']-k)*(2.2 if abs(s['k']-k)<.4 else 3.2)+(0 if s['lay']==lay(v) else 6 if s['lay']=='pp' else 2.2)+(s['name'] in used[-2:])*2.6+max(0,d+.25-s['end'])*.5+s.get('R',False)*1.2+(s.get('vib',False)!=(d>.8))*1.1);used.append(s['name'])
            r=2**((K[i0:i1]-s['k'])/12);cum=np.cumsum(r);e=np.clip((shade(L,k,v)-s['b'])*.85,-24,4)+(warm if warm is not None else 0);xs=eq(s['x'],e);xs=xs/xs[int((.12 if not even or i else .08)*48000):int(min(s['end'],1.5 if not even else max(.3,min(1.5,d+(.15 if i else 0))))*48000)].std()*10**(-span*(1-v)/20);skip=0
            if i:
                per=48000/(440*2**((s['k']-69)/12));m=int(lp*2.2*48000);ref=mix[i0:i0+m];best=-9
                for c in np.arange(0,per,per/48):
                    q=np.interp((.13+.05*.5)*48000+c+cum[:m],np.arange(len(xs)),xs);z=(q*ref).sum()/np.sqrt((q*q).sum()*(ref*ref).sum()+1e-12)
                    if z>best: best,skip=z,(.13+.05*.5)*48000+c
                Q.append(best)
            lim=min(s['end']*48000,len(xs)-2);pos=skip+cum;A_,B_=.40*lim,.88*lim;ov=pos>B_
            if ov.any(): q=(pos-B_)%(2*(B_-A_));pos=np.where(ov,np.where(q<B_-A_,B_-q,A_+(q-(B_-A_))),pos)
            z=np.interp(pos,np.arange(len(xs)),xs);tt=np.arange(len(z))/48000+s0;g=np.ones(len(z))
            if i: u=smo((tt-(a-lp))/(2*lp));mix[i0:i1]*=(1-u);g*=u
            z=z*g;mix[i0:i1]+=z
        mix*=D*np.where(t>e0-a0,np.exp(-(t-(e0-a0))/.038),1);L_=e0-a0;mix*=1+.10*np.sin(np.pi*np.clip(t/max(L_,.1),0,1));mix[-240:]*=np.linspace(1,0,240);p=int(a0*48000);mix=mix[:len(y)-p];y[p:p+len(mix)]+=mix
    return y
Q=[]
