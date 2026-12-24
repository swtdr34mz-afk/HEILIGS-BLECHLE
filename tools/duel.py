"""The physical player against real players with the same notes (for comparing only)."""
import sys;sys.path[:0]=['/home/claude/work'];from solo_test import *;import player as pl;from player import *
def notes(nm):
    p,lo,hi,inst,a,b=P[nm];x=ld(p);x=x[int(a*48000):int(b*48000)];x/=abs(x).max();N_,_=analyse(x,lo,hi);c,l=centroid(x);l-=np.percentile(l,99);tune=np.median([k-round(k) for _,_,k in N_]);E=[];off=.0
    for i,(s,e,k) in enumerate(N_):
        key=int(round(k-tune));v=float(np.clip(.80+np.median(l[s:e])/24,.12,.85));t=s*.005+off;end=e*.005+off;nx=N_[i+1] if i+1<len(N_) else None;joined=nx is not None and nx[0]-e<14;E.append((t,1,key,v))
        if not joined: E.append((end-.04,0,key,0))
    return x,E,tune,lo,hi
def ltas(x):
    X=abs(np.fft.rfft(np.lib.stride_tricks.sliding_window_view(x,4096)[::1024]*np.hanning(4096)))**2;e=X.sum(1);X=X[e>e.max()*.02].mean(0);fr=np.fft.rfftfreq(4096,1/48000);c=100*2**(np.arange(0,20)/3);c=c[c<8000];o=np.array([10*np.log10(X[(fr>=q/2**(1/6))&(fr<q*2**(1/6))].sum()+1e-12) for q in c]);return c,o-10*np.log10(X.sum())
SET=json.load(open(W+'kinds.json')) if os.path.exists(W+'kinds.json') else {}
def KT(nm,**k):
    q=dict(slide=nm=='TBN',heavy={'TPT':1,'HRN':1.25,'TBN':1.3,'TUB':1.8}[nm]);q.update(SET.get(nm,{}));q.update(k);K=kind(json.load(open(W+f'fit_{nm}.json')),OPEN[nm],**q);R_={'TPT':(52,86),'HRN':(36,77),'TBN':(38,72),'TUB':(24,60)}[nm];f_=W+f'tune_{nm}.npy'
    h=hash(K.tobytes());g=W+f'tune_{nm}_{h}.npy'
    import hashlib;g=W+f'tune_{nm}_{hashlib.md5(K.tobytes()+open(D+"/../dsp/lips.h","rb").read()).hexdigest()[:8]}.npy'
    if os.path.exists(g): T=np.load(g)
    else: T,b=table(K,*R_);np.save(g,T);print(nm,'bad',b)
    return K,T
if __name__=='__main__':
    fig,ax=plt.subplots(4,1,figsize=(19,15));i=0
    for nm,ins in(('Trompete','TPT'),('Posaune','TBN')):
        x,E,tune,lo,hi=notes(nm);K,T=KT(ins);y,tr=blow(K,T,E,len(x)/48000,life=.5,tongue=.6,vib=.15);y=y/abs(y).max();c,a=ltas(x);_,b=ltas(y);print(nm,'Hz  ',c.astype(int));print('  echt',a.round().astype(int));print('  wir ',b.round().astype(int))
        for w,q in(('echt',x),('wir',y)):
            f_,l=centroid(q);l-=np.percentile(l,99);k=l>-14;Na,ch=analyse(q,lo,hi);o=np.array(ch);print(nm,w,'centre',np.percentile(f_[k],[10,50,90]).astype(int),'level',np.percentile(l,[10,25,50,75]).round(1),'notes',len(Na),'changes',len(o),'dip',np.percentile(o[:,3],[10,50,90]).round(),'ms',np.percentile(o[:,4],[10,50,90]).round());ax[i].specgram(q/abs(q).max()+1e-9,NFFT=1024,Fs=48000,noverlap=768,vmin=-140,vmax=-40,cmap='magma');ax[i].set_ylim(0,7000);ax[i].set_xlim(0,6);ax[i].set_title(nm+' '+w);i+=1
    plt.tight_layout();plt.savefig(W+'duel.png',dpi=58)
