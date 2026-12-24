exec(open('/tmp/smp.py').read())
O,T,P=pickle.load(open('/tmp/libs.pkl','rb'));R=pickle.load(open('/tmp/ab_real.pkl','rb'));J=pickle.load(open('/tmp/ab_notes.pkl','rb'))
def seq(n,x):
    ev=sorted(J[n][1],key=lambda e:(e[0]));on=[e for e in ev if e[1]=='on'];N=[]
    for i,e in enumerate(on):
        off=min([q[0] for q in ev if q[1]=='off' and q[2]==e[2] and q[0]>e[0]] or [e[0]+.5]);nx=on[i+1][0] if i+1<len(on) else 1e9;b=min(off,nx);s=x[int((e[0]+.05)*48000):int(b*48000)-1000];lv=20*np.log10(s.std()+1e-6) if len(s)>500 else -40;bound=bool(N) and e[0]-N[-1][1]<.03 and N[-1][2]!=e[2]
        if b-e[0]>.08: N.append([e[0],b,e[2],lv,bound])
    top=max(n[3] for n in N)
    for q in N: q[3]=max(q[3]-top,-14)*.8
    return N
for n,L,br,sl,room in(('Posaune3',O,600,True,.07),('Posaune1',O,420,True,.05),('Trompete',P,1050,False,.12)):
    x=R[n][:int(10.2*48000)];N=[q for q in seq(n,R[n]) if q[0]<9.7];print(n,len(N),'bound',sum(q[4] for q in N));y=play(N,L,br,sl)[:len(x)];z=body(y,x);o=[]
    for w,q in((0,x),(1,z)):
        q=np.stack([q,q],1).astype('f4');q=roomy(q*(.05/q.std()),room=room,size=.34,stage=.2) if w else q;q=q*(.12/q.std());q[-4800:]*=np.linspace(1,0,4800)[:,None];o+=[q,np.zeros((38400,2))]
    save(np.concatenate(o),f'V7 {n} - A deine, D echte Aufnahmen gespielt');pickle.dump(z,open(f'/tmp/D_{n}.pkl','wb'))
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,ax=plt.subplots(6,1,figsize=(20,24));c=0
for n in('Posaune3','Posaune1','Trompete'):
    for w,q in(('A',R[n]),('D',pickle.load(open(f'/tmp/D_{n}.pkl','rb')))): q=q[:480000];ax[c].specgram(q/abs(q).max()+1e-9,NFFT=2048,Fs=48000,noverlap=1536,vmin=-140,vmax=-40,cmap='magma');ax[c].set_ylim(0,5000);ax[c].set_title(n+w);c+=1
plt.tight_layout();plt.savefig('/home/claude/work/proof.png',dpi=46)
