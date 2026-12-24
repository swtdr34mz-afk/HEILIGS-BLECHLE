"""Writes dsp/kinds.inc: every instrument's parts (from fit_lips.py), its tuning table and what the mutes do."""
import ctypes as CT;from player import *
q_=CT.CDLL('/home/claude/work/libsheet.so');q_.sh.argtypes=[CT.c_int,CT.c_float,CT.c_int,A]
def hats(fr): x=np.log(np.clip(fr,BAND[0],BAND[-1]));return np.stack([np.interp(x,np.log(BAND),np.eye(11)[i]) for i in range(11)],-1)
def mute(inst,m,lo,hi):
    X=[];Y=[]
    for key in range(lo,hi,3):
        a=np.zeros(120,'f4');b=np.zeros(120,'f4');q_.sh(inst,key,0,a);q_.sh(inst,key,m,b);f_=440*2**((key-69)/12)*np.arange(1,41);k=(f_<8000);
        for d in(0,1,2): X.append(hats(f_[k]));Y.append(np.clip((b-a).reshape(3,40)[d][k],-25,20))
    X=np.concatenate(X);Y=np.concatenate(Y);g=np.linalg.solve(X.T@X+np.eye(11)*.5,X.T@Y);return g-g.max()+(3 if m==1 else 5)
#      name  fit   open slide heavy keys
ALL=[('TPT','TPT',46,0,1.0,(52,88)),('FLG','FLG',46,0,1.08,(52,82)),('HRN','HRN',29,0,1.25,(34,80)),('TBN','TBN',34,1,1.3,(38,74)),('BTB','BTB',34,1,1.45,(31,67)),('EUP','EUP',34,0,1.4,(38,72)),('TUB','TBF',29,0,1.7,(27,62)),('CTB','TUB',22,0,1.95,(21,58))]
if __name__=='__main__':
    ks=[];ts=[];ms=[];q=lambda x:','.join('%.5gf'%float(v) if '.' in '%.5g'%float(v) or 'e' in '%.5g'%float(v) else '%.5g.f'%float(v) for v in x)
    for i,(nm,ft,op,sl,hv,(lo,hi)) in enumerate(ALL):
        p=W+f'fit_{ft}.json'
        if not os.path.exists(p): print('no fit yet',ft);p=W+'fit_'+{'FLG':'TPT','EUP':'TBN','BTB':'TBN','TBF':'TBN','TUB':'TBN','HRN':'TBN'}[ft]+'.json'
        K=kind(json.load(open(p)),op,sl,hv);T,bad=table(K,lo,hi);print(nm,'keys',lo,hi,'bad',len(bad),sorted({b[0] for b in bad}))
        ks.append('{{'+q(K[:13])+'},'+q(K[13:18])+','+('true' if sl else 'false')+','+('true' if nm=='HRN' else 'false')+','+q(K[19:20])+','+q([dict(TPT=7000,FLG=4800,HRN=12000,TBN=4500,BTB=4000,EUP=3000,TUB=1150,CTB=1000)[nm]])+',{'+q(K[20:31])+'}}');ts.append('{'+','.join('{{%s},{%s}}'%(q(r[:4].round(3)),q(r[4:].round(1))) for r in T)+'}')
        ms.append('{{0,0,0,0,0,0,0,0,0,0,0},'+','.join('{'+q(bells(mute(i,m,max(lo,41),hi)).round(2))+'}' for m in(1,2))+'}')
    open(D+'/../dsp/kinds.inc','w').write('/* written by tools/kinds.py: the parts of every instrument, how far its tones lie above the plain resonance and how loud the bare tone is, by key and breath; what the mutes do */\nconstexpr Kind KINDS[NBRASS] = {\n'+',\n'.join(ks)+'};\nconstexpr Tuned TUNED[NBRASS][128] = {\n'+',\n'.join(ts)+'};\nconstexpr float MUTES[NBRASS][3][NB] = {\n'+',\n'.join(ms)+'};\n')
