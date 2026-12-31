import sys,wave
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve,resample_poly
lines,dest=sys.argv[1:3]
R=48000;END=28.5;N=int(R*END);rng=np.random.default_rng(7)
DRIP,LIT,PRESS,GO,ASK1,CLICK1,SAY1,ASK2,MARK,ASK3,CARD,CLICK2,SAY3,LAST=.8,1.,3.3,4.,5.7,8.,8.3,11.3,13.5,17.3,19.5,21.,21.2,24.5
music=np.zeros((N,2));hits=np.zeros((N,2));voice=np.zeros((N,2))
def T(d):return np.arange(int(R*d))/R
def filt(x,f,kind,o=2):return sosfilt(butter(o,f,kind,fs=R,output='sos'),x)
def put(bus,x,t,g=1.,pan=0.):
    i=int(t*R)
    if i<0:x=x[-i:];i=0
    x=x[:N-i]
    if len(x)<1:return
    a=(pan+1)*np.pi/4;bus[i:i+len(x),0]+=x*g*np.cos(a)*1.414;bus[i:i+len(x),1]+=x*g*np.sin(a)*1.414
def noise(d):return rng.standard_normal(int(R*d))
def sweep(f0,f1,d,k):
    t=T(d);return np.sin(2*np.pi*(f1*t+(f0-f1)*(1-np.exp(-k*t))/k))
def boom(f0=140,f1=34,d=2.2,k=9):
    t=T(d);return np.tanh(2.2*sweep(f0,f1,d,k)*np.exp(-t*2.2))*.8+filt(noise(d),500,'low')*np.exp(-t*7)*.35
def kick():
    t=T(.32);return np.tanh(1.8*sweep(170,47,.32,30)*np.exp(-t*9))+filt(noise(.32),3000,'high')*np.exp(-t*220)*.2
def clap():
    t=T(.35);e=sum(np.where(t>=o,np.exp(-(t-o)*(90 if o<.02 else 17)),0) for o in(0,.011,.022));return filt(noise(.35),[900,5200],'band')*e*.5
def hat(d=.05):return filt(noise(d),8000,'high')*np.exp(-T(d)*70)*.35
def saw(f,d,det=.004):
    t=T(d);return sum(2*((f*(1+q)*t+p)%1)-1 for q,p in((-det,.1),(0,.5),(det,.8)))/3
def whoosh(d,top=5200):
    t=T(d);u=t/d;e=np.sin(np.pi*u**1.5)**2;n=noise(d);lo=filt(n,700,'low')*2;hi=filt(n,[900,top],'band');return (lo*(1-u)+hi*u)*e
def riser(d):
    t=T(d);u=t/d;return (filt(noise(d),[1200,9000],'band')*u**3*.5+np.sin(2*np.pi*(90*t+200*t*t/d))*u**2*.25)
def ping(f,d=.6,k=9):
    t=T(d);return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.01*t)*np.exp(-t*12))*np.exp(-t*k)*np.minimum(t*900,1)
def tap():
    t=T(.12);return filt(noise(.12),[1500,7000],'band')*np.exp(-t*140)*.9+np.sin(2*np.pi*190*t)*np.exp(-t*60)*.7
def drip():
    t=T(.35);return np.sin(2*np.pi*(420*t+1500*t*t))*np.exp(-t*15)*.6+filt(noise(.35),[1500,7000],'band')*np.exp(-t*24)*.35
def buzz(d):
    t=T(d);g=np.interp(t,[0,.05,.14,.2,.26,.4],[0,1,1,.3,.3,1]);return np.tanh(3*saw(100,d,.001))*g*np.exp(-t*3)*.2
root=[36.71,36.71,43.65,32.70]
def section(a,b,full):
    s=.5;n=int(round((b-a)/s))
    for i in range(n):
        t=a+i*s
        put(music,kick(),t,.72)
        if full and i%2==1:put(music,clap(),t,.34)
        for q in range(4):
            put(music,hat(),t+q*.125,.30 if q==2 else .13,.25 if q%2 else -.25)
            f=root[(i//4)%4]*(2 if q in(1,3) else 1);x=saw(f*1.0,.125);x=filt(x,520 if full else 320,'low')*np.minimum(1,(.125-T(.125))*60)
            put(music,x,t+q*.125,.0 if q==0 else .46)
def pad(a,b,notes,g):
    d=b-a;t=T(d);e=np.minimum(1,t/.8)*np.minimum(1,(d-t)/.8)
    for i,f in enumerate(notes):put(music,filt(saw(f,d,.006),900,'low')*e,a,g,(-.5,.5,0,.3)[i%4])
D=[146.83,174.61,220.0];F=[130.81,174.61,220.0]
put(music,filt(noise(4.2),160,'low')*np.minimum(1,T(4.2)/.6),0,.5)
pad(1.0,4.3,[73.42,110,146.83],.10)
put(hits,drip(),DRIP,.9);put(hits,boom(),DRIP+.02,.75);put(hits,buzz(.9),LIT,.8)
put(hits,riser(1.1),GO-1.0,.55);put(hits,tap(),PRESS-.02,.9);put(hits,ping(587,.8,5),PRESS,.16)
put(hits,boom(190,38,2.4),GO+.12,1.0);put(hits,whoosh(1.3),GO-.45,.75)
section(4.0,10.0,False);section(10.0,16.0,True);section(16.0,19.0,True);section(22.0,24.0,True);put(music,kick(),21.,.72)
put(music,riser(1.0),18.4,.12)
pad(4.0,10.,D,.045);pad(10.,16.,F,.05);pad(16.,21.,D,.05);pad(19.4,21.1,[73.42,110,138.59],.09);pad(21.,24.5,F,.055)
for t in(9.8,15.8,22.4):put(hits,whoosh(1.2),t-.05,.75);put(hits,boom(120,40,1.0,12),t+.5,.35)
for a,b in((4.3,5.3),(9.9,11.),(15.9,17.),(22.4,23.9)):
    for k in range(6):put(hits,whoosh(.16,8000),a+(b-a)*k/6,.22,.7*(-1)**k)
for t in(ASK1,ASK2,ASK3):put(hits,ping(880,.35,14),t-.2,.10)
for t in(CLICK1,CLICK2):put(hits,tap(),t,1.0);put(hits,boom(150,42,1.1,14),t+.01,.5 if t==CLICK1 else .3)
put(hits,tap(),MARK,.6);put(hits,ping(740,.5),MARK,.16);put(hits,ping(1109,.7),MARK+.12,.16);put(hits,boom(120,42,.9,14),MARK,.35)
put(hits,ping(554,.6),CARD,.18);put(hits,ping(554,.6),CARD+.16,.14);put(hits,ping(1175,.9,6),CLICK2+.16,.14);put(hits,ping(1568,1.,6),CLICK2+.26,.11)
put(hits,riser(1.4),LAST-1.4,.5);put(hits,boom(200,32,3.6,8),LAST,1.1);put(hits,buzz(.9),LAST,.6);pad(24.3,28.5,[73.42,110,146.83,220],.11)
put(hits,drip(),LAST+2.6,.25)
for name,t,g in(('ask1',ASK1,1),('say1',SAY1,1),('ask2',ASK2,1),('say2',MARK+.2,1),('ask3',ASK3,1),('say3',SAY3,1.45)):
    w=wave.open(f'{lines}/{name}.wav');x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,w.getnchannels()).mean(1)/32768;x=resample_poly(x,R,w.getframerate())
    x=filt(x,90,'high');x*=.13/np.sqrt((x[np.abs(x)>.02]**2).mean());put(voice,x,t,g)
t=T(2.4);ir=np.stack([noise(2.4),noise(2.4)],1)*np.exp(-t*2.6)[:,None];ir=filt(ir.T,[250,5000],'band').T;ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(hits[:,c]*.9+music[:,c]*.12+voice[:,c]*.12,ir[:,c])[:N] for c in(0,1)],1)
env=np.sqrt(filt((voice**2).mean(1),6,'low',1).clip(0));duck=1/(1+7*env)
mix=(music*.62+hits*.62+wet*.22)*duck[:,None]+voice*1.75
tt=np.arange(N)/R;mix*=np.clip((END-tt)/.6,0,1)[:,None]
mix=np.tanh(mix*1.05);mix*=.89/np.abs(mix).max()
w=wave.open(dest,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes((mix*32767).astype('<i2').tobytes())
