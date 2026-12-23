exec(open('/tmp/band.py').read())
import re as _r;src=open('/home/claude/heiligs-blechle/tools/demos.py').read()
def grab(fn,var):
    b=src[src.index(f'def {fn}():'):];return eval(_r.search(rf'\b{var}=(\[.*?\])(?:\n|;)',b,_r.S)[1])
def fin(q,name): save(q,name)
R=pickle.load(open('/tmp/ab_real.pkl','rb'));K=[(.25,.62,55),(.64,.86,57),(.87,1.25,59),(1.27,2.14,62),(2.72,3.10,60),(3.12,3.32,62),(3.33,3.74,64),(3.75,4.52,67),(5.11,5.49,53),(5.5,5.73,55),(5.74,6.15,57),(6.16,6.9,60),(7.6,7.97,58),(7.98,8.23,60),(8.25,8.64,62),(8.65,9.68,65)]
def ab(x,y,name,room): x=np.stack([x,x],1)*(.12/x[abs(x)>.02*abs(x).max()].std());save(np.concatenate([x,np.zeros((36000,2)),dress(y,room)]),name)
N=[(a,(K[i+1][0] if i%4!=3 else b),k,.60+.03*(i%4),i%4!=0) for i,(a,b,k) in enumerate(K)];ab(R['Posaune3'][:int(10.2*48000)],perform(N,LIB['TBN'],True,secs=10.2),'V9 Posaune gebunden - A deine, D echte Toene',.09)
S=[(.27,.78,46),(.87,1.40,50),(1.50,2.02,51),(2.11,4.52,53)];N=[(a+o,b+o-.03,k,.52,False) for o in(0,4.93) for a,b,k in S];ab(R['Posaune1'][:int(10.2*48000)],perform(N,LIB['TBN'],secs=10.2),'V9 Posaune gestossen - A deine, D echte Toene',.07)
fin(dress(perform(tune(grab('d3','n'),.72,sw=[(0,.95),(3,1.15),(9,.8),(14,1.25),(20,1),(24,1.15),(29,.8)]),LIB['TBN'],True),.16),'V9 Posaune solo')
fin(dress(perform(tune(grab('d5','a'),.66),LIB['HRN'],span=17),.22,.5),'V9 Waldhorn solo')
n=grab('d6','n');fin(dress(perform(tune(n,.7,sw=[(0,1),(12,1.05),(18,1)]),LIB['TUB']),.15),'V9 Tuba solo')

# the whole brass: real players, each with his own notes, time and seat
def tutti():
    src2=src[src.index('def d8():'):src.index('def d9():')];c=eval(_r.search(r'c=(\[\(8.*?\])\n',src2,_r.S)[1]);rng=np.random.default_rng(3);T=26*1.;Y=np.zeros((int(28*48000),2))
    def put(y,pan,g,far):
        n=min(len(y),len(Y));d=int(abs(pan)*.0075*48000);a=y[:n]*g*np.sqrt(.5*(1+abs(pan)));b=np.concatenate([np.zeros(d),y[:n]])[:n]*g*np.sqrt(.5*(1-abs(pan)*.85))
        for k_ in range(4): t=int((.009+.03*rng.random())*48000);b=b+np.concatenate([np.zeros(t),y[:n]])[:n]*g*.16*(1 if k_&1 else -1);t=int((.009+.03*rng.random())*48000);a=a+np.concatenate([np.zeros(t),y[:n]])[:n]*g*.16*(1 if k_&2 else -1)
        L_,R_=(b,a) if pan>0 else (a,b);Y[:n,0]+=L_;Y[:n,1]+=R_
    s=[(.5,50,.9),(.25,50,.8),(.25,50,.85),(.5,57,.95),(.5,55,.85),(.5,53,.9),(.5,52,.85),(1.,50,1.)]*2
    for lib,o,pan,g,hi in((LIB['TPT'],24,-.55,.55,1),(IOWA,24,-.3,.5,1),(LIB['TPT'],19,-.1,.4,1),(LIB['TBN'],12,.5,.7,0),(LIB['TBN'],7,.75,.6,0),(LIB['HRN'],12,-.85,.6,0),(LIB['HRN'],7,-.7,.5,0),(LIB['TBN'],0,.3,.7,0),(LIB['TUB'],-12,.05,.9,0)):
        t=.2+rng.random()*.014;N=[]
        for d,k,v in s:
            kk=k+o; kk=k+24 if o==19 and k==50 else kk;N.append((t,t+d*.52-.05,kk,np.clip(v*.95,.2,1),False));t+=d*.52
        put(perform(N,lib,seed=int(rng.integers(1e6)),breath=2.2,offs=rng.normal()*.05,secs=8),pan,g,0)
    t0=t+.35;b=.62;parts={}
    seats=[(LIB['TUB'],0.05,.9),(LIB['TBN'],.35,.7),(LIB['TBN'],.55,.7),(LIB['HRN'],-.8,.75),(LIB['HRN'],-.6,.7),(LIB['TBN'],.8,.55),(LIB['TPT'],-.4,.5),(IOWA,-.15,.45),(LIB['TPT'],.1,.4)]
    dyn=[.40,.78,.60,.80,.97]
    for vi in range(9):
        lib,pan,g=seats[vi]
        for dbl in range(2):
            t=t0;N=[]
            for ci,(d,ks,v) in enumerate(c):
                k=ks[min(vi,len(ks)-1)];
                while k<min(int(round(s_['k'])) for s_ in lib)-3: k+=12
                N.append((t,t+d*b-.02,k,dyn[ci],ci>0 and N[-1][2]!=k));t+=d*b
            y=perform(N,lib,seed=int(rng.integers(1e6)),breath=3.5,offs=rng.normal()*.055,secs=28)
            q=np.arange(len(y))/48000;y*=np.interp(q,[0,t0,t0+4.6,t0+5,t0+9.5,t0+10,t0+14],[.5,.42,1.15,1,1,.8,1.1]);put(y,np.clip(pan+(-.18 if dbl else .1),-.95,.95),g,0)
    return Y[:int((t+1.6)*48000)]
fin(dress(tutti(),.24,.52,.3),'V9 Volle Wucht')
