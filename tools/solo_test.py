"""A real player's part and ours with the same notes, read out of the recording. For comparing only, the recordings stay outside the repo."""
import sys;sys.path[:0]=['/home/claude/work'];from truth import *;from allt import analyse;from phrase import load as ld,centroid,pitch
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
B='/home/claude/ref/midi-ddsp.github.io/samples/dataset_show/'
P={'Trompete':(B+'normal/AuSep_1_tpt_05_Entertainer_01.wav',170,1100,TPT,0,8.),'Posaune':(B+'badcase/AuSep_2_tbn_22_Rejouissance_02.wav',70,520,TBN,.3,9.5)}
def part(nm):
    p,lo,hi,inst,a,b=P[nm];x=ld(p);x=x[int(a*48000):int(b*48000)];x/=abs(x).max();N,_=analyse(x,lo,hi);c,l=centroid(x);l-=np.percentile(l,99);tune=np.median([k-round(k) for _,_,k in N]);E=[];off=.015
    for i,(s,e,k) in enumerate(N):
        key=int(round(k-tune));v=float(np.clip(.95+np.median(l[s:e])/17,.15,1));t=s*.005+off;end=e*.005+off
        nx=N[i+1] if i+1<len(N) else None;joined=nx is not None and nx[0]-e<14
        E.append((t,'on',key,v));E.append((N[i+1][0]*.005+off+.03 if joined else end-.02,'off',key))
    y=render(E,len(x)/48000,inst=inst,mono=1,room=0,stage=0,sag=0,volume=.1,vib=.12,vibHz=5.4 if inst==TPT else 4.7,tongue=.6,life=.6,bend=tune).astype(float);return x,y,len(N)
if __name__=='__main__':
    fig,ax=plt.subplots(4,1,figsize=(19,15));i=0
    for nm in P:
        x,y,n=part(nm);c,A=third(x[:,None]) if False else (None,None);z=y.mean(1)
        for w,q in(('echt',x),('wir',z)): f,l=centroid(q);l-=np.percentile(l,99);k=l>-14;print(nm,w,'centre',np.percentile(f[k],[10,50,90]).astype(int),'level',np.percentile(l,[10,25,50,75]).round(1));ax[i].specgram(q/abs(q).max()+1e-9,NFFT=1024,Fs=48000,noverlap=768,vmin=-140,vmax=-40,cmap='magma');ax[i].set_ylim(0,7000);ax[i].set_xlim(0,6);ax[i].set_title(nm+' '+w);i+=1
        lo,hi=P[nm][1:3];o=np.array(analyse(z,lo,hi)[1]);print('  ours: changes',len(o),'dip',np.percentile(o[:,3],[10,50,90]).round(),'ms',np.percentile(o[:,4],[10,50,90]).round())
        R=dict(room=.08,size=.34,stage=.2);a=roomy(np.stack([x,x],1)*.3,**R);b=roomy(y,**R);b*=np.sqrt((a**2).mean()/(b**2).mean());save(np.concatenate([a,np.zeros((24000,2)),b]),f'V4 0 {nm} - erst echt, dann wir')
    plt.tight_layout();plt.savefig('/home/claude/work/solo.png',dpi=58)
