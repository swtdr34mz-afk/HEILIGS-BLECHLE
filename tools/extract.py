"""The colour of the brass from the measurements: python3 extract.py brass.pkl ../dsp/measured.inc"""
import sys,pickle,numpy as np
K=96;r=pickle.load(open(sys.argv[1],'rb'));out=open(sys.argv[2],'w')
out.write('/* Measured, not sampled (tools/dissect.py, extract.py): level (dB, all of them together = 0) and phase of the overtones,\n   from recordings of real instruments (VSCO 2 CE, CC0). Per anchor key: soft, middle, loud. */\nstruct Anchor { int key; float lv[3][96]; float ph[96]; };\n')
def col(q):
    t=q['t'];s=(t>.35)&(t<min(2.4,t[-1]-.3))
    if s.sum()<8: s=t>.15
    P=(abs(q['A'][:,s])**2).mean(1);N=(q['R'][:,s]**2).mean(1);L=np.full(K,np.nan);n=min(K,len(P));good=P[:n]>3*N[:n];L[:n]=10*np.log10(np.maximum(P[:n]-N[:n],1e-15))
    last=next((k for k in range(4,n-3) if not good[k:k+3].any()),n)      # from here on it is only the room's noise
    if last<K:
        a=max(1,last//2);x=np.log2(np.arange(a,last)+1.);sl=np.clip(np.polyfit(x,L[a:last],1)[0] if last-a>2 else -24,-60,-18);ref=np.mean(L[max(0,last-3):last]);L[last:]=ref+sl*np.log2((np.arange(last,K)+1.)/last)
    z=q['A'][:n][:,s];rel=z*np.exp(-1j*np.arange(1,n+1)[:,None]*np.angle(z[0]));th=np.zeros(K);th[:n]=np.angle((rel/np.abs(rel).clip(1e-12)).mean(1))
    return np.maximum(L-10*np.log10((10**(L/10)).sum()),-110),th
SETS={'TPT':('TPT','TPV'),'TPH':('TPH',),'TPS':('TPS',),'HRN':('HRN',),'HRM':('HRM',),'TBN':('TBN','TBV'),'TUB':('TUB',),'OLD':('OTB',)}
for nm,src in SETS.items():
    D={}
    for q in r:
        if q['name'] not in src: continue
        if q['name']=='TBV': continue      # one strength only
        vs=[p['v'] for p in r if p['name']==q['name'] and p['key']==q['key']];vm=max(vs)
        lay=1 if vm==1 else int(round((q['v']-1)/(vm-1)*2))
        D.setdefault(q['key'],{}).setdefault(lay,[]).append(col(q))
    M={k:{l:(np.mean([c[0] for c in v],0),v[0][1]) for l,v in d.items()} for k,d in D.items()}
    f=lambda x:np.convolve(np.pad(x,4,'edge'),np.ones(9)/9,'valid')
    def diff(a,b):
        d=[m[b][0]-m[a][0] for m in M.values() if a in m and b in m];return f(np.mean(d,0)) if d else None
    d02=diff(0,2);d01=diff(0,1);d12=diff(1,2)
    if d01 is None: d01=d02*.5
    if d12 is None: d12=d02*.5 if d02 is not None else d01
    F=lambda v,p=1:','.join(f'{x:.{p}f}f' for x in v)
    out.write(f'static const Anchor {nm}[] = {{\n')
    for k in sorted(M):
        m=M[k];g=lambda l:m[l][0]
        if 1 not in m: a1=.5*(g(0)+g(2)) if 0 in m and 2 in m else g(0)+d01 if 0 in m else g(2)-d12
        else: a1=g(1)
        a0=g(0) if 0 in m else a1-d01;a2=g(2) if 2 in m else a1+d12;ph=m[max(m)][1]
        nrm=lambda L:L-10*np.log10((10**(L/10)).sum())
        L=[nrm(x) for x in(a0,a1,a2)]
        c=[(10**(x/10)*np.arange(1,K+1)).sum()*440*2**((k-69)/12) for x in L];print(nm,k,'centre',[int(x) for x in c],L[2][:10].round().astype(int))
        out.write(f'{{{k},{{{{{F(L[0])}}},{{{F(L[1])}}},{{{F(L[2])}}}}},{{{F(ph,2)}}}}},\n')
    out.write(f'}};\nstatic const int N{nm} = {len(M)};\n')
