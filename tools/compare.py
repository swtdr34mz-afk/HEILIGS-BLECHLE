"""The real one next to ours: python3 compare.py brass.pkl VSCO/Brass OUT.png"""
import sys,pickle,glob,numpy as np,matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
from dissect import take,load,SETS,SR
from play import *
REV={v:k for k,v in {'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}.items()}
def feat(q):
    P=abs(q['A'])**2;t=q['t'];s=(t>.4)&(t<1.4);n=np.arange(1,len(P)+1)[:,None];tot=P.sum(0);T=tot[s].mean();G=np.array([.02,.04,.07,.11,.17,.26,.4])
    lv=10*np.log10(P[:,s]+1e-12);sd=[(lv[k]-lv[k].mean()).std() for k in(0,1,3,7,14)]
    return dict(level=np.interp(G,t,10*np.log10(tot/T+1e-9)).round(1),centre=np.interp(G,t,(P*n).sum(0)/tot*q['F']).astype(int),end=int((P[:,s]*n).sum()/P[:,s].sum()*q['F']),cents=np.interp(G,t,1200*np.log2(q['hz']/np.median(q['hz'][s]))).astype(int),sd=np.round(sd,1))
def spec(x):
    e=np.abs(x);on=np.argmax(e>.06*e.max());x=x[max(0,on-2400):][:int(1.1*SR)];w=1536;h=192;F=np.array([np.abs(np.fft.rfft(x[i:i+w]*np.hanning(w),4096)) for i in range(0,len(x)-w,h)]).T;return 20*np.log10(F/F.max()+1e-6)
if __name__=='__main__':
    r=pickle.load(open(sys.argv[1],'rb'));J=[('TPT',TPT,60),('TPT',TPT,74),('HRN',HRN,50),('TBN',TBN,46),('TBN',TBN,53),('TUB',TUB,34),('TUB',TUB,41)]
    fig,ax=plt.subplots(len(J),4,figsize=(19,3.1*len(J)))
    for i,(nm,inst,key) in enumerate(J):
        qs=sorted([q for q in r if q['name']==nm and q['key']==key],key=lambda q:q['v']);
        for j,(q,vel) in enumerate(((qs[0],.25),(qs[-1],.95))):
            y=render([(.1,'on',key,vel),(4,'off',key)],4.6,inst=inst,room=.10,stage=.3,sag=0,vib=0,tongue=.41,volume=.2).mean(1);o=take((f'x_{REV[key%12]}{key//12-2}_v1',nm),y)
            print(nm,key,'soft' if j==0 else 'LOUD')
            for w,z in(('real',q),('ours',o)): f=feat(z);print('  ',w,*[f'{a} {b}' for a,b in f.items()])
            real=load(glob.glob(f"{sys.argv[2]}/{SETS[nm]}/{glob.escape(q['file'])}")[0])
            for c,(w,z) in enumerate((('real',real),('ours',y))): a=ax[i,2*j+c];a.imshow(spec(z)[:900],origin='lower',aspect='auto',vmin=-75,vmax=0,extent=(0,1.1,0,10.5),cmap='magma');a.set_title(f"{nm} {key} {'soft' if j==0 else 'loud'} {w}",fontsize=9)
    plt.tight_layout();plt.savefig(sys.argv[3],dpi=60)
