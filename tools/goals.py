"""The colours to aim at, taken from the reference players (recordings outside the repo). Mid: as played. Soft and loud: moved the way the sample library's instrument moves with strength."""
import pickle,json,sys;from userbone import *;import userbone as U
r=pickle.load(open('/home/claude/work/brass.pkl','rb'));W='/home/claude/work/'
def gather(files,lo,hi):
    U.LOW,U.HIGH=lo,hi;G={}
    for i in files:
        x,M=notes(i)
        for a,b,k,p in segments(x,M):
            if b-a>.22:
                P,nz=spec(x,a+.08,b-.05,k)
                if nz<-25: G.setdefault(k,[]).append(P[:20])
    return {k:np.mean(v,0) for k,v in G.items()}
def slope(name,v,mid):
    X=[];Y=[]
    sp=lambda q:10*np.log10((abs(q['A'][:,(q['t']>.4)&(q['t']<1.4)])**2).mean(1)[:24]+1e-12)
    for q in r:
        if q['name']==name and q['v']==v:
            m=[z for z in r if z['name']==name and z['v']==mid and z['key']==q['key']]
            if m: a,b=sp(q),sp(m[0]);X+=list(np.log2(440*2**((q['key']-69)/12)*np.arange(1,len(a)+1)/500));Y+=list(np.clip((a-a[:4].max())-(b-b[:4].max()),-30,30))
    return np.polyfit(X,Y,1)
def write(name,G,soft,loud,keys,tilt=0,frm=800):
    """tilt: dB per octave taken away above frm. A key nobody played: the nearest one's curve over frequency"""
    T={};A=sorted(G)
    for k in keys:
        n=min(A,key=lambda a:abs(a-k));f_=440*2**((k-69)/12)*np.arange(1,21);g=G[n] if abs(n-k)<2 else np.interp(np.log(f_),np.log(440*2**((n-69)/12)*np.arange(1,21)),G[n]);g=g-tilt*np.maximum(0,np.log2(f_/frm));x_=np.log2(f_/500)
        for l,c in enumerate((soft,None,loud)):
            q=g+(0 if c is None else np.clip(c*x_,-14,14)*.8);T[f'{k},{l}']=np.maximum(q-10*np.log10((10**(q/10)).sum()),-60).tolist()
    json.dump(T,open(W+f'goal_{name}.json','w'))
B=gather((1,2,3),50,700);T=gather([f'tpt/{n}' for n in(2,3,4,5)],150,1300);print('bone',sorted(B),'trumpet',sorted(T))
s,l=slope('OTB',1,3)[0],slope('OTB',5,3)[0];v=sorted({q['v'] for q in r if q['name']=='TPT'});st=slope('TPT',v[-1],v[0])[0];print('slopes',s,l,st)
write('TBN',B,min(s,-1.5),l,(46,50,53,58,62,67));write('BTB',B,-1.5,l,(38,43,50,57),1.2,500);write('EUP',B,-1.5,3.5,(45,50,55,60),2.5,500)
write('TPT',T,-max(1.5,st*.5),max(1.5,st*.6),(58,60,62,65,69,72,77));write('FLG',T,-1.5,2.,(55,62,67,72),4.5,900)
def gather2(files,lo,hi,floor):
    U.LOW,U.HIGH=lo,hi;G={}
    for i in files:
        x,M=notes(i)
        for a,b,k,p in segments(x,M):
            if b-a>.18:
                P,nz=spec(x,a+.06,b-.03,k)
                if nz<floor: G.setdefault(k,[]).append((nz,P[:20]))
    return {k:np.mean([q for _,q in sorted(v,key=lambda a:a[0])[:6]],0) for k,v in G.items()}
def write3(name,keys,soft,mid,loud,ts=0,tl=0):
    T={}
    for k in keys:
        f_=440*2**((k-69)/12)*np.arange(1,21);x_=np.log2(f_/500)
        for l,(G,t) in enumerate(((soft,ts),(mid,0),(loud,tl))):
            ns=sorted(G,key=lambda a:abs(a-k))[:3];w=[1/(.5+abs(n-k)) for n in ns];q=sum(c*np.interp(np.log(f_),np.log(440*2**((n-69)/12)*np.arange(1,21)),G[n]) for c,n in zip(w,ns))/sum(w);q=q+np.clip(t*x_,-15,15);T[f'{k},{l}']=np.maximum(q-10*np.log10((10**(q/10)).sum()),-60).tolist()
    json.dump(T,open(W+f'goal_{name}.json','w'))
H2=gather2(['hrn/2'],50,900,-14);H3=gather2(['hrn/3'],50,900,-22);F=gather2(['flg/1'],150,1300,-20);TU=gather2(['tub/1','tub/2'],28,360,-12)
print({k:[len(g) for g in(H2,H3,F,TU)] for k in 'n'},sorted(TU))
write3('HRN',(46,50,53,58,62,67,70),H2,H2,H3,-2.5,1.);write3('FLG',(58,62,65,69,73),F,F,F,-1.5,3.)
write3('TBF',(36,41,45,50,54,58),TU,TU,TU,-1.5,3.5);write3('TUB',(31,36,41,45,50),TU,TU,TU,-1.5,3.5)
