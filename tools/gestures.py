"""How real players begin and hold a note, as curves (no sound): python3 gestures.py starts.pkl brass.pkl ../dsp/gestures.inc
Every curve: how far the overtones 1,2,4,8,16,32 (between them: a straight line) are above or below the held tone in dB, and the pitch in cents."""
import sys,pickle,numpy as np
KN=np.array([1,2,4,8,16,32.]);TG=np.concatenate([np.arange(0,60,4),np.arange(60,140,8),np.arange(140,420,20)])/1000.      # 39 moments
def basis(n):
    x=np.log2(np.arange(1,n+1));k=np.log2(KN);B=np.array([np.interp(x,k,np.eye(6)[i]) for i in range(6)]).T;return B
def curves(q,sus):
    """dB against the held tone at the knots, for every frame"""
    P=abs(q['A'])**2;n=min(len(P),64);P=P[:n];s=sus[:n];good=(s>s.max()*1e-5)&(np.arange(n)<64);noise=np.median((q['R'][:n]**2),1)
    D=10*np.log10((P+1e-15)/(s[:,None]+1e-15));w=(np.maximum(s/s.max(),1e-9)**.25)*good;B=basis(n);M=(B*w[:,None]).T@B+np.eye(6)*.02*w.sum()/6
    # neighbouring knots stay together where nothing was measured
    for i in range(5): M[i,i]+=.03*w.sum();M[i+1,i+1]+=.03*w.sum();M[i,i+1]-=.03*w.sum();M[i+1,i]-=.03*w.sum()
    return np.linalg.solve(M,(B*w[:,None]).T@np.clip(D,-45,18))
FAM={'TPTS':0,'HRNS':1,'TBNS':2,'TUBS':3};F2={'TPT':0,'HRN':1,'TBN':2,'TUB':3}
if __name__=='__main__':
    r=pickle.load(open(sys.argv[1],'rb'));G=[];rej=0
    for q in r:
        t=q['t'];P=abs(q['A'])**2;tot=P.sum(0);vm=max(p['v'] for p in r if p['name']==q['name'] and p['key']==q['key'] and ('stac' in p['file'])==('stac' in q['file']))
        end=t[np.where(tot>tot.max()*.1)[0][-1]];long='stac' not in q['file'];s=(t>.4)&(t<1.4) if long else (t>.10)&(t<max(.17,min(.3,end-.06)))
        if s.sum()<3: rej+=1;continue
        sus=P[:,s].mean(1);C=curves(q,sus);T=10*np.log10(tot/tot[s].mean()+1e-9);c=1200*np.log2(np.maximum(q['hz'],1)/np.median(q['hz'][s]))
        i0=np.argmax(T>-24);t0=t[i0];rel=np.argmax(T>-17);c=c.copy();c[:rel]=c[rel];c=np.clip(c,-260,160)
        hold=.40 if long else max(.1,end-.07)          # a short note tells nothing after its end
        g=np.array([np.interp(t0+TG,t,x) for x in C]);cc=np.interp(t0+TG,t,c);f=np.clip((hold-TG)/.04,0,1);
        if long: f=np.clip((TG[-1]-TG)/.12,0,1)
        g=np.clip(g*f,-40,14);cc=cc*f
        if g[:3,:].max()>12 or T[i0:][:200].max()>13 or np.abs(cc[25:]).max()>120: rej+=1;continue
        dyn=.6 if vm==1 else .22+.73*(q['v']-1)/(vm-1);G.append((FAM[q['name']],q['key'],dyn,g,cc,long))
    G.sort(key=lambda x:x[:3]);print('beginnings',len(G),'left out',rej,[sum(g[0]==f for g in G) for f in range(4)])
    L=[]
    for q in pickle.load(open(sys.argv[2],'rb')):
        if q['name'] not in F2: continue
        t=q['t'];P=abs(q['A'])**2;tot=P.sum(0);end=t[np.where(tot>tot.max()*.12)[0][-1]]-.35;
        if end<2.9: continue
        s=(t>.55)&(t<end);C=curves(q,P[:,s].mean(1));u=np.arange(.6,min(end,4.4),.02);X=np.array([np.interp(u,t,x) for x in C]+[np.interp(u,t,1200*np.log2(q['hz']/np.median(q['hz'][s])))])
        k=np.arange(len(u));X-=np.array([np.polyval(np.polyfit(k,x,2),k) for x in X]);X=X[:,:112]
        if X.shape[1]<112 or np.abs(X[:2]).max()>7 or np.abs(X[6]).max()>30: continue
        vm=max(p['v'] for p in [q]);L.append((F2[q['name']],q['key'],q['v'],np.clip(X,-15,15)))
    print('held',len(L),[sum(g[0]==f for g in L) for f in range(4)],'spread dB',np.round([np.mean([x[3][i].std() for x in L]) for i in range(7)],2))
    o=open(sys.argv[3],'w');o.write('/* Written by tools/gestures.py: how real players begin (START) and hold (HELD) a note, as curves, not as sound.\n   Quarter dB against the held tone at the overtones 1,2,4,8,16,32, then the pitch in 2 cents. Measured on VSCO 2 CE (CC0). */\n')
    o.write('constexpr int NSTART = %d, NHELD = %d, NT = %d, NH = 112;\nstatic const float TGRID[NT] = {%s};\n'%(len(G),len(L),len(TG),','.join('%.3ff'%x for x in TG)))
    o.write('struct Start { signed char fam, key, dyn; signed char v[7][NT]; };\nstatic const Start START[NSTART] = {\n')
    J=lambda a:'{'+','.join(str(int(x)) for x in np.clip(np.round(a),-127,127))+'}'
    for f,k,d,g,c,_ in G: o.write('{%d,%d,%d,{%s}},\n'%(f,k,round(d*100),','.join([J(x*3.2) for x in g]+[J(c/2)])))
    o.write('};\nstruct Held { signed char fam, key, v; signed char x[7][NH]; };\nstatic const Held HELD[NHELD] = {\n')
    for f,k,v,X in L: o.write('{%d,%d,%d,{%s}},\n'%(f,k,v,','.join([J(x*8) for x in X[:6]]+[J(X[6]*4)])))
    o.write('};\n')
    for f in range(4):
        for lo,hi,n in((0,.4,'soft'),(.8,1,'loud')):
            g=[x for x in G if x[0]==f and lo<=x[2]<=hi]
            if g: a=np.mean([x[3] for x in g],0);print(f,n,len(g),'k1',a[0][[0,2,5,10,15,20,25]].round().astype(int),'k8',a[3][[0,2,5,10,15,20,25]].round().astype(int),'cents',np.mean([x[4] for x in g],0)[[0,2,5,10,15,20,25]].round().astype(int))
