exec(open('/tmp/flow.py').read())
N=[];t=.2
for k,v in((41,.55),(46,.6),(34,.6),(53,.62),(36,.75)): N.append((t,t+.9,k,v,False));t+=1.15
t+=.4;t1=t
for i,k in enumerate((34,36,38,39,41,43,45,46,45,43,41,38)): N.append((t,t+.38,k,.54+.012*min(i,8),i>0));t+=.38
N[-1]=(N[-1][0],N[-1][1]+.8,)+N[-1][2:];t+=1.5;t2=t;M=[(.5,34,.72,0),(.5,41,.66,0),(.5,38,.7,0),(.5,41,.66,0),(1.,46,.74,0),(.5,45,.58,0),(.5,43,.56,1),(1.,41,.58,1),(.5,39,.54,0),(.5,36,.54,1),(2.2,34,.55,1)]
for i,(d,k,v,b) in enumerate(M): N.append((t,t+d-(0 if i+1<len(M) and M[i+1][3] else .10),k,v,bool(b)));t+=d
T=t+1.3;print('bound from %.1f, melody from %.1f, length %.1f'%(t1,t2,T))
y=flow(N,LIB['TUB'],7,None,lapse=.050,secs=T,even=True);print('in step',np.round(Q,2))
save(dress(y,.13,.46),'Tuba - nur die echten Toene')
e=20*np.log10(np.sqrt(np.convolve(y**2,np.ones(720)/720,'same'))+1e-6);print('level',[round(float(np.median(e[int((a+.1)*48000):int((b-.05)*48000)])),1) for a,b,*_ in N]);print('dips',[round(float(np.median(e[int((a-.12)*48000):int((a-.06)*48000)])-e[int((a-.05)*48000):int((a+.07)*48000)].min()),1) for a,b,k,v,bd in N if bd])
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(20,6));ax.specgram(y/abs(y).max()+1e-9,NFFT=6144,Fs=48000,noverlap=5400,vmin=-140,vmax=-40,cmap='magma');ax.set_ylim(0,1500);plt.tight_layout();plt.savefig('/home/claude/work/t5.png',dpi=48)
