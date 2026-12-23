exec(open('/tmp/proof2.py').read().split("for n,L,br,sl,room")[0])
OCT=np.array([110,180,300,480,750,1200,1900,3000,5000.])
def bands(x): X=abs(np.fft.rfft(x*np.hanning(len(x)),1<<17))**2;F=np.fft.rfftfreq(1<<17,1/48000);return np.array([10*np.log10(X[(F>c/1.35)&(F<c*1.35)].sum()+1e-9) for c in OCT])
def noise(s):
    x=s['x'][9600:9600+32768]; 
    if len(x)<16000: return -10
    X=abs(np.fft.rfft(x*np.hanning(len(x))))**2;F=np.fft.rfftfreq(len(x),1/48000);f=440*2**((s['k']-69)/12);r=(F/f)%1;z=(F>150)&(F<5000);h=(r<.2)|(r>.8);return 10*np.log10(X[z&~h].sum()/X[z&h].sum())
for L in(O,P):
    for s in L: s['nz']=noise(s)
def eq(y,g):
    n=len(y);Y=np.fft.rfft(y,n+9600);F=np.fft.rfftfreq(n+9600,1/48000);return np.fft.irfft(Y*10**(np.interp(np.log(np.maximum(F,1)),np.log(OCT),g)/20),n+9600)[:n]
def goal(x,N):
    """the wanted player's body, note by note, smoothed over neighbouring keys"""
    G=[(q[2],bands(x[int((q[0]+.08)*48000):int((q[1]-.03)*48000)])) for q in N if q[1]-q[0]>.2];G=[(k,b-10*np.log10((10**(b/10)).sum())) for k,b in G];return lambda k:np.average([b for _,b in G],axis=0,weights=[np.exp(-abs(a-k)/2.5) for a,_ in G])
def perform(n,L,sl,gap,seed=2):
    x=R[n];N=[q for q in seq(n,x) if q[0]<9.7];g=goal(x,N);rng=np.random.default_rng(seed);y=np.zeros(int(12*48000));used=[]
    for i,(a,b,k,lv,_) in enumerate(N):
        G=g(k);nx=N[i+1][0] if i+1<len(N) else 99;pr=N[i-1] if i else None;bound=sl and pr is not None and a-pr[1]<.03;tied=nx-b<.03
        def cost(s):
            z=bands(s['x'][7200:7200+int(max(.3,min(b-a,1.))*48000)]);z=z-10*np.log10((10**(z/10)).sum());d=(G-z)[1:8];return abs(d-d.mean()*0).mean()*.35+abs(s['k']-k)*1.1+max(0,s['nz']+24)*.35+(s['name'] in used[-2:])*2+max(0,b-a+.1-s['end'])*1+s['sd']*5
        s=min(L,key=cost);used.append(s['name']);d=b-a-(gap if tied and not sl else -.012 if tied else 0)
        z=note(s,k+rng.normal()*.025,d,skip=.03 if bound else 0,glide=(.06+.02*rng.random()) if bound else 0,bend=np.clip((pr[2]-k)*.45,-1.6,1.6) if bound else 0,rel=.016 if tied else .05)
        q=z[int(.06*48000):int(d*48000)];h=bands(q);h=h-10*np.log10((10**(h/10)).sum());e=np.clip((G-h)*.8,-9,7);e[0]=min(e[0],3);e[-2:]=np.minimum(e[-2:],3);z=eq(z,e);z*=10**((lv+rng.normal()*.4)/20)/z[int(.06*48000):int(d*48000)].std()
        if bound: w=int(.045*48000);z[:w]*=np.linspace(.12,1,w)**1.3
        p=int(a*48000);z=z[:len(y)-p];y[p:p+len(z)]+=z;print(k,s['name'].replace('Sum_SHTrumpet_','').replace('Trombone_Sustain_',''),round(s['nz']),end='; ')
    print();return x[:int(10.2*48000)],y[:int(10.2*48000)]
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,ax=plt.subplots(6,1,figsize=(20,24));c=0
for n,L,sl,gap,room in(('Posaune3',O,True,0,.08),('Posaune1',O,False,.0,.06),('Trompete',P,False,.055,.12)):
    x,y=perform(n,L,sl,gap);o=[]
    for w,q in((0,x),(1,y)):
        ax[c].specgram(q/abs(q).max()+1e-9,NFFT=2048,Fs=48000,noverlap=1536,vmin=-140,vmax=-40,cmap='magma');ax[c].set_ylim(0,5000);ax[c].set_title(n+'AD'[w]);c+=1
        q=np.stack([q,q],1).astype('f4');q=roomy(q*(.05/q.std()),room=room,size=.34,stage=.2) if w else q;q=q*(.12/q.std());q[-4800:]*=np.linspace(1,0,4800)[:,None];o+=[q,np.zeros((38400,2))]
    save(np.concatenate(o),f'V7 {n} - A deine, D echte Aufnahmen gespielt')
plt.tight_layout();plt.savefig('/home/claude/work/proof.png',dpi=46)
