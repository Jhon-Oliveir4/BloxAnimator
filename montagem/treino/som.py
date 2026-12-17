import os,wave,json,numpy as np
from pathlib import Path

sr=48000
mix=np.zeros((537600,2))
rng=np.random.default_rng(42)
def put(at,x,vol,pan=0):
 i=round(at*sr);n=min(len(x),len(mix)-i)
 mix[i:i+n]+=x[:n,None]*vol*np.sqrt([1-pan,1+pan])
def time(d):return np.arange(round(d*sr))/sr
def sweep(at,a,b,d,v,p=0,c=0):
 t=time(d);w=np.cumsum(a*(b/a)**(t/d))*(2*np.pi/sr)
 x=(np.sin(w)+c*np.sin(2*w)+.12*np.sin(3*w))*np.sin(np.pi*(t/d)**.53)**1.6
 put(at,x,v,p)
def noise(at,d,v,k,p=0):
 t=time(d);x=np.convolve(rng.normal(size=len(t)),np.ones(k)/np.sqrt(k),'same')
 put(at,x*np.sin(np.pi*t/d)**2,v,p)
def pluck(at,n,v,d,p=0):
 t=time(d);f=440*2**((n-69)/12);w=2*np.pi*f*t+.5*np.sin(2*np.pi*4*t)*t
 x=(np.sin(w)+.37*np.sin(2*w)+.22*np.sin(3.01*w)+.13*np.sin(4.13*w))*np.exp(-5*t/d)*(1-np.exp(-900*t))
 put(at,x,v,p)
# Motivo de pizzicato em perguntas e respostas
for start,notes in [(0,[38,57,62,66,45,62,57]),(1.8,[43,59,66]),(4.27,[42,54,57,49]),(5.4,[47,66]),(7.83,[40,56]),(10.2,[38,50,54,57,62])]:
 for i,n in enumerate(notes):
  a=start+i*(.133 if start>10 else .218)
  pluck(a,n,.14 if n<50 else .083,.54 if n<50 else .33,(-1)**i*.27)
  if n<50:noise(a,.07,.031,3)
  if i%2:noise(a,.043,.025,1,.32)
for i,a in enumerate([.25,2.7,5.8,6.45,8.2]):
 with wave.open(str(next(Path('vozes').glob(f'fala_{i:03}*')))) as f:
  x=np.frombuffer(f.readframes(f.getnframes()),dtype='<i2')/32768.
 if i in (0,4):
  put(a,np.interp(np.arange(0,len(x),.88),np.arange(len(x)),x),.43, -.15 if not i else .16)
  noise(a-.047,.092,.038,2)
 else:
  put(a,x,.14,.1)
  t=time(.265);w=2*np.pi*np.cumsum((175+135*np.exp(-((t-.047)/.045)**2)-290*t)*(1+.022*rng.normal(size=len(t))))/sr
  sig=sum(np.sin(j*w+.1*j)*np.exp(-j*.23) for j in range(1,13))
  put(a,np.tanh(sig*1.5)*np.sin(np.pi*(t/.265)**.59)**2,.45,.09)
  noise(a+.02,.19,.081,10,.1)
noise(.015,.21,.08,21,-.28)
sweep(.02,620,160,.145,.14)
sweep(1.83,370,819,.23,.13,.22,.27)
sweep(2.19,625,955,.115,.115,.24)
sweep(3.36,411,990,.124,.21,-.15,.3)
sweep(3.48,740,1240,.12,.173,-.13)
noise(3.69,.31,.102,65)
sweep(3.71,587,105,.28,.22,.12)
noise(3.968,.22,.17,40)
sweep(3.974,158,42,.27,.51,0,.28)
sweep(4.01,328,897,.098,.28,.18,.35)
sweep(4.15,90,54,.18,.2)
for i,n in enumerate([83,90,95]):pluck(5.56+.05*i,n,.118,.47,.21)
noise(6.98,.23,.075,17)
sweep(7.045,218,1004,.36,.24,.07,.28)
sweep(7.5,844,142,.27,.15)
for i in range(2):
 noise(7.742+i*.048,.135,.19,20,(-1)**i*.36)
 sweep(7.742+i*.048,157,49,.18,.31)
noise(8.025,.156,.09,11)
sweep(9.695,300,584,.21,.143,.22)
noise(10.06,.14,.088,7)
noise(10.213,.068,.116,3)
sweep(10.187,127,45,.46,.41,0,.31)
for f,v in [(1568,.19),(2352,.08),(3136,.055)]:
 t=time(.72);put(10.221,np.sin(t*f*2*np.pi)*np.exp(-7*t)*(1-np.exp(-650*t)),v,.08)
sweep(10.29,237,171,.237,.24,0,.6)
sweep(10.89,168,82,.22,.29)
dry=mix.copy()
for ms,v in [(39,.084),(63,.067),(103,.05),(152,.029),(219,.021)]:
 n=ms*48;mix[n:]+=dry[:-n,::-1]*v
mix=np.tanh(1.25*mix)
mix[-3840:]*=np.linspace(1,0,3840)[:,None]
with wave.open('mix.wav','wb') as f:
 f.setparams((2,2,sr,0,'NONE','NONE'));f.writeframes((mix*30700).astype('<i2').tobytes())
