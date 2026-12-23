exec(open('/tmp/smp.py').read())
from collections import defaultdict
def cut(p,lo,hi):
    x=rd(p);x=x-x.mean();e=np.sqrt(np.convolve(x**2,np.ones(960)/960,'same'));top=np.percentile(e,95);th=max(top*.03,np.percentile(e,3)*4);on=e>th;d=np.diff(on.astype(int));A=np.where(d==1)[0];Z=np.where(d==-1)[0];Z=[z for z in Z if len(A) and z>A[0]];S=[]
    for a,z in zip(A,Z):
        if S and a-S[-1][1]<.12*48000: S[-1][1]=z
        else: S.append([a,z])
    L=[];lay=re.search(r'(novib|vib)\.(pp|mf|ff)',p)
    for a,z in S:
        if z-a<.5*48000: continue
        y=x[max(0,a-2400):z+4800];g=np.sqrt(np.convolve(y**2,np.ones(240)/240,'same'));t=np.percentile(g,85);i=int(np.argmax(g>t*.10));i=max(0,i-int(.010*48000));y=y[i:];g=g[i:]
        P=[f0(y[int(q*48000):int(q*48000)+4096],lo,hi)[0] for q in np.arange(.15,len(y)/48000-.35,.08)];P=np.array([q for q in P if q>0])
        if len(P)<3: continue
        f=np.median(P);end=np.where(g>t*.35)[0].max()/48000;c=abs(np.fft.rfft(y[7200:7200+16384]*np.hanning(16384)))**2 if len(y)>24000 else None
        if c is None: continue
        fr=np.fft.rfftfreq(16384,1/48000);rms=y[4800:int(min(end,1.)*48000)].std();L.append(dict(k=69+12*np.log2(f/440),x=y/rms,end=end,cen=(c*fr).sum()/c.sum()/f,name=f"{lay[1]}.{lay[2]}.{69+12*np.log2(f/440):.0f}",sd=np.std(12*np.log2(P/f)),vib=lay[1]=='vib',lay=lay[2],db=20*np.log10(rms)))
    return L
if __name__=='__main__':
    A=[]
    for d in('Trumpet_novib','Trumpet_vib'):
        for p in sorted(glob.glob(f'/home/claude/ref/iowa/tpt/{d}/*.aiff')): A+=cut(p,140,1400)
    pickle.dump(A,open('/tmp/iowa_tpt.pkl','wb'));G=defaultdict(list)
    for s in A: G[s['vib'],s['lay']].append(s)
    for g,v in G.items(): print(g,len(v),'keys',[int(round(s['k'])) for s in v],'cents off',np.round([100*(s['k']-round(s['k'])) for s in v]).astype(int)[:12],'len',np.percentile([s['end'] for s in v],[0,50,100]).round(1),'centre Hz',int(np.median([s['cen']*440*2**((s['k']-69)/12) for s in v])),'dB',round(np.median([s['db'] for s in v]),1))
