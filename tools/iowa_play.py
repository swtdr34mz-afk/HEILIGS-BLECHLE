exec(open('/tmp/proof3.py').read().split("def perform(")[0].replace("for L in(O,P):","for L in ():"))
sys.path[:0]=['/tmp'];A=pickle.load(open('/tmp/iowa_tpt.pkl','rb'))
def perform(N,L,seed=4,want=None,lay='mf'):
    """N: (start, end, key, loudness 0..1, slurred). One player: the recorded note of exactly this key, never the same one twice running"""
    rng=np.random.default_rng(seed);y=np.zeros(int((max(q[1] for q in N)+1.5)*48000));last=None;used=[]
    for i,(a,b,k,v,sl) in enumerate(N):
        nx=N[i+1] if i+1<len(N) else None;tied=nx is not None and nx[0]-b<.03;d=b-a;lay_='pp' if v<.4 else 'mf' if v<.75 else 'ff'
        def cost(s): return abs(s['k']-k)*2.2+(s['lay']!=lay_)*2.5+(s['vib']!=(d>.75))*1.2+(s['name'] in used[-3:])*4+max(0,d+.1-s['end'])*3+(s['vib'] and d<.5)*1.
        s=min(L,key=cost);used.append(s['name']);slur=sl and i>0;n2=tied and nx[4]
        dd=d+.030 if n2 else d-(.045+.02*rng.random()) if tied else d
        z=note(s,k+rng.normal()*.03,dd,skip=(.085+.03*rng.random()) if slur else 0,glide=.018 if slur else 0,bend=np.clip((N[i-1][2]-k)*.25,-.8,.8) if slur else 0,rel=.012 if n2 else .020 if tied else .045)
        if slur: w=int(.030*48000);z[:w]*=np.linspace(0,1,w)**.8
        # what is left of the breath: a phrase leads somewhere
        t=np.arange(len(z))/48000;z*=1+.10*np.sin(np.pi*np.clip(t/max(dd,.1),0,1));z*=10**((-15*(1-v)+rng.normal()*.5)/20);p=max(0,int((a+rng.normal()*.004)*48000));z=z[:len(y)-p];y[p:p+len(z)]+=z;print(k,s['name'],end='; ')
    print();return y
def out(o,name): save(np.concatenate(o),name)
def dress(y,room,size=.4): q=np.stack([y,y],1).astype('f4');q=roomy(q*(.05/q.std()),room=room,size=size,stage=.3);return q*(.11/q[abs(q).max(1)>.02].std())
if __name__=='__main__':
    import userbone as U;U.LOW,U.HIGH=150,1300;x=U.rec('tpt/2')[:15*48000];o=U.rec;U.rec=lambda j:o(j)[:16*48000];_,M=U.notes('tpt/2');S=U.tidy(U.segments(o('tpt/2')[:16*48000],M));lv=np.array([s[3] for s in S]);N=[]
    for j,(a,b,k,p) in enumerate(S):
        if b>14.8: break
        nx=S[j+1][0] if j+1<len(S) else 99;N.append((a,min(b+.03,nx-.0),k,float(np.clip(.62+(p-np.median(lv))/30,.42,.74)),False))
    print(len(N),[(round(q[0],2),q[2]) for q in N]);y=perform(N,A)[:15*48000];g=bands(x)-bands(y);g-=np.average(g[1:7]);print('body',g.round(1));z=eq(y,np.clip(g*.6,-6,6));X=np.stack([x,x],1)*(.12/x.std());out([X,np.zeros((36000,2)),dress(z,.17)],'V8 Trompete - A deine, D echte Toene')
    n=[(2,67,.5,1),(1,72,.6,1),(1,74,.6,1),(3,75,.68,1),(1,74,.6,0),(1.5,72,.6,1),(.5,70,.55,1),(2,67,.55,0),(2,65,.55,1),(1,68,.6,1),(1,72,.65,1),(2,79,.85,1),(1,77,.8,1),(1,75,.75,1),(1.5,74,.72,1),(.5,72,.65,1),(1,71,.65,1),(1,74,.65,1),(5,72,.55,0)]
    t=.2;N=[];pb=False
    for d,k,v,b in n: N.append((t,t+d*.7-(0 if b else .12),k,v,pb));t+=d*.7;pb=bool(b)
    y=perform(N,A);out([dress(eq(y,np.clip(g*.6,-6,6)),.24,.5)],'V8 Trompete solo - unser Stueck')
    import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
    fig,ax=plt.subplots(3,1,figsize=(20,13))
    for a,q,nm in zip(ax,(x,z,y),('A','D','solo')): a.specgram(q/abs(q).max()+1e-9,NFFT=2048,Fs=48000,noverlap=1536,vmin=-140,vmax=-40,cmap='magma');a.set_ylim(0,7000);a.set_title(nm)
    plt.tight_layout();plt.savefig('/home/claude/work/iowa.png',dpi=48)
