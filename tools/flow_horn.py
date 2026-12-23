exec(open('/tmp/flow.py').read())
N=[];t=.2
for k,v in((53,.55),(57,.58),(60,.62),(65,.74),(48,.5)): N.append((t,t+.85,k,v,False));t+=1.1
t+=.4;t1=t
for i,k in enumerate((53,55,57,58,60,62,64,65,64,62,60,57)): N.append((t,t+.36,k,.5+.014*min(i,8),i>0));t+=.36
N[-1]=(N[-1][0],N[-1][1]+.7,)+N[-1][2:];t+=1.4;t2=t;M=[(.75,53,.72,0),(.25,53,.66,0),(1.,60,.78,0),(1.6,65,.86,0),(.5,64,.6,0),(.5,62,.58,1),(1.,60,.56,1),(.5,57,.5,0),(.5,58,.5,1),(2.2,53,.45,1)]
for i,(d,k,v,b) in enumerate(M): N.append((t,t+d-(0 if i+1<len(M) and M[i+1][3] else .09),k,v,bool(b)));t+=d
T=t+1.3;print('bound from %.1f, melody from %.1f, length %.1f'%(t1,t2,T))
y=flow(N,LIB['HRN'],5,None,lapse=.042,secs=T,even=True);print('in step',np.round(Q,2))
save(dress(y,.15,.46),'Waldhorn - nur die echten Toene')
e=20*np.log10(np.sqrt(np.convolve(y**2,np.ones(720)/720,'same'))+1e-6);print('level',[round(float(np.median(e[int((a+.1)*48000):int((b-.05)*48000)])),1) for a,b,*_ in N]);print('dips',[round(float(np.median(e[int((a-.12)*48000):int((a-.06)*48000)])-e[int((a-.05)*48000):int((a+.07)*48000)].min()),1) for a,b,k,v,bd in N if bd])
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(20,6));ax.specgram(y/abs(y).max()+1e-9,NFFT=2048,Fs=48000,noverlap=1700,vmin=-140,vmax=-40,cmap='magma');ax.set_ylim(0,4000);plt.tight_layout();plt.savefig('/home/claude/work/t4.png',dpi=48)
