"""SAG: six keys struck at the same instant. When does each note stand, is every beginning its own?   python3 sag_test.py"""
from live import *
keys=(35,47,54,65,71,73)
def starts(sag,strikes=4):
    e=L.mk(48000);[L.bank(e,j,p.ctypes.data,len(p)) for j,p in enumerate(PCM)];L.sag(e,sag);R=[]
    for s in range(strikes):
        y=np.zeros((2,57600),'f4');[L.on(e,0,k,.8,0) for k in keys];L.run(e,y[0].ctypes.data,y[1].ctypes.data,33600);[L.off(e,k) for k in keys];L.run(e,y[0,33600:].ctypes.data,y[1,33600:].ctypes.data,24000);x=y.sum(0);t=np.arange(33600)/48000;row=[]
        for k in keys:
            f=440*2**((k-69)/12);h=next(n for n in range(1,9) if all(abs(12*np.log2(f*n*1./(440*2**((o-69)/12)*m)))>.6 for o in keys if o!=k for m in range(1,20))) if any(all(abs(12*np.log2(f*n/(440*2**((o-69)/12)*m)))>.6 for o in keys if o!=k for m in range(1,20)) for n in range(1,9)) else 1
            z=np.abs(np.convolve(x[:33600]*np.exp(-2j*np.pi*f*h*t),np.hanning(2400),'same'));full=np.median(z[16000:30000]);row.append(np.argmax(z>.5*full)/48)
        R.append(row)
    L.del_(e);return np.array(R)
for s in(0,1/3,2/3,1):
    R=starts(s);print('SAG %.2f  half strength after ms, four strikes:'%s,*[' '.join('%3.0f'%v for v in r) for r in R],sep='\n   ');print('   spread inside a chord %.0f ms, between strikes %.0f ms'%(np.mean(R.max(1)-R.min(1)),np.mean(R.max(0)-R.min(0))))
