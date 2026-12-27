import numpy as np
from scipy import signal
from scipy.fft import rfft, rfftfreq
from vbi_lib import *
from ex_stag import run_staggered

r = roughness(v * t)
r = r - r[0]
w, z, mid, F = run_staggered(r)
acc_axle, acc_body = z[:, 1], z[:, 2]
fs = 1 / dt

# contact-point displacement recovered from the vehicle response
yc_true = w + r
yc = z[:, 0] + (mu * acc_axle + ms * acc_body) / kt

# contact-point acceleration: second derivative along the path
ac_bridge = signal.savgol_filter(w, 51, 3, deriv=2, delta=dt)
ac_total = signal.savgol_filter(yc, 51, 3, deriv=2, delta=dt)

# smartphone record: anti-aliasing and 100 Hz sampling
acc_phone = signal.decimate(acc_body, 10, ftype='fir')
fs_phone = fs / 10

def spectrum(x, fs, nfft=2**15):
    x = signal.detrend(x) * signal.get_window('hann', len(x))
    return rfftfreq(nfft, 1 / fs), np.abs(rfft(x, nfft))

def peak(x, fs, lo, hi):
    f, X = spectrum(x, fs)
    s = (f > lo) & (f < hi)
    p, _ = signal.find_peaks(X[s], prominence=0.05 * X[s].max())
    return f[s][p], X[s][p]
if __name__=='__main__':
    rel=lambda a,b:np.linalg.norm(a-b)/np.linalg.norm(b)
    print('yc err',rel(yc[5:],yc_true[5:]))
    for n,x,f in(('bridge contact',ac_bridge,fs),('total contact',ac_total,fs),('body',acc_body,fs),('axle',acc_axle,fs),('phone',acc_phone,fs_phone)):
        a,b=peak(x,f,0.5,30); i=np.argsort(b)[::-1][:6]; print(n,np.round(a[i],2),np.round(b[i]/b.max(),2))
    print('acc',np.ptp(mid)*1e3, F.min(),F.max(), len(acc_phone), np.abs(acc_body).max())
    w0,*_=run_staggered(r*0); 
    a,b=peak(signal.savgol_filter(w0,51,3,deriv=2,delta=dt),fs,.5,30);i=np.argsort(b)[::-1][:5];print('smooth road',a[i],b[i]/b.max())
    M=np.array([[mu,0],[0,ms]]);K=np.array([[ks+kt,-ks],[-ks,ks]]);print('veh f',np.sqrt(np.linalg.eigvals(np.linalg.solve(M,K)))/2/np.pi)
    np.savez('sig.npz',w=w,z=z,mid=mid,F=F,r=r,yc=yc,acb=ac_bridge,act=ac_total,ph=acc_phone,w0=w0)
