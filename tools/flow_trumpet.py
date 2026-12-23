exec(open('/tmp/flow.py').read())
import play as pl
N=[];t=.2
for k,v in((60,.55),(65,.6),(69,.62),(72,.68),(67,.5)): N.append((t,t+.75,k,v,False));t+=1.0          # single notes
t+=.5;t1=t
for i,k in enumerate((60,62,64,65,67,69,70,72,70,69,67,65)): N.append((t,t+.30,k,.52+.012*min(i,8),i>0));t+=.30                            # a bound scale
N[-1]=(N[-1][0],N[-1][1]+.7,)+N[-1][2:];t+=1.3;t2=t
for i,(d,k,v,b) in enumerate([(.9,65,.55,0),(.45,69,.58,1),(.45,72,.62,1),(1.3,74,.70,1),(.45,72,.6,0),(.45,70,.58,1),(.9,69,.58,1),(.45,67,.52,0),(.45,69,.55,1),(1.9,65,.5,1)]): N.append((t,t+d-(0 if i+1<10 and [0,1,1,1,0,1,1,0,1,1][i+1] else .09),k,v,bool(b)));t+=d
T=t+1.2;print('bound from %.1f, melody from %.1f, length %.1f'%(t1,t2,T))
E=[];
for i,(a,b,k,v,bd) in enumerate(N): nb=i+1<len(N) and N[i+1][4];E+=[(a,'on',k,v),(b+(.05 if nb else 0),'off',k)]
old=pl.render(E,T,inst=0,mono=1,room=0,stage=0,sag=0,volume=.1,vib=.25,vibHz=5.2,tongue=.5,life=.55).mean(1).astype(float)
warm=np.array([0,0,0,1,1,-.5,-2,-2.5,-3,-4,-5.]);new=flow(N,IOWA,3,warm,secs=T);print('in step',np.round(Q,2))
def rm(y): return dress(y,.2,.46)
z=np.concatenate([rm(old),np.zeros((72000,2)),rm(new)]);save(z,'Trompete - erst vorher, dann nachher');print('after starts at %.1f'%(T+1.5))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,ax=plt.subplots(2,1,figsize=(20,11))
for a,q in zip(ax,(old,new)): a.specgram(q/abs(q).max()+1e-9,NFFT=2048,Fs=48000,noverlap=1700,vmin=-140,vmax=-40,cmap='magma');a.set_ylim(0,6000)
plt.tight_layout();plt.savefig('/home/claude/work/t1.png',dpi=50)
e=20*np.log10(np.sqrt(np.convolve(new**2,np.ones(480)/480,'same'))+1e-6)
print('dips at bound changes dB',[round(float(np.median(e[int((a-.12)*48000):int((a-.06)*48000)])-e[int((a-.04)*48000):int((a+.06)*48000)].min()),1) for a,b,k,v,bd in N if bd])
