import numpy as np, wave, struct
sr=44100; dur=56.0; t=np.arange(int(sr*dur))/sr
L=np.zeros_like(t); R=np.zeros_like(t)
def freq(midi): return 440*2**((midi-69)/12)
def add(midi,start,length,pan,amp=0.16,vib=4.5):
    i0=int(start*sr); i1=min(len(t),int((start+length)*sr)); tt=t[i0:i1]-start
    env=np.minimum(1,tt/1.2)*np.minimum(1,(length-tt)/1.8); env=np.clip(env,0,1)**1.5
    ph=2*np.pi*freq(midi)*tt + 0.004*np.sin(2*np.pi*vib*tt)
    tone=(np.sin(ph)+0.35*np.sin(2*ph)+0.12*np.sin(3*ph))*env*amp
    L[i0:i1]+=tone*np.sqrt((1-pan)/2); R[i0:i1]+=tone*np.sqrt((1+pan)/2)
# low held ground: D2/A2 breathing, unresolved
for s in range(0,52,13):
    add(38,s,15,-0.3,0.10,3.1); add(45,s+2,13,0.3,0.07,3.7)
# melody: a walk that keeps not arriving home. D minor-ish, ends on E (the 9th) not D.
melody=[(62,2,4),(65,5,4),(69,8,5),(67,12,3),(65,15,4),(64,18,4),(62,21,3),
        (60,24,4),(62,27,4),(65,30,3),(72,33,5),(69,37,4),(67,40,3),(65,43,4),(64,47,8)]
for i,(m,s,l) in enumerate(melody):
    add(m,s,l,pan=-0.4+0.8*(i%3)/2,amp=0.15,vib=4.2+0.3*(i%4))
# a second, quieter voice answering a third below, late, like someone in another room
for m,s,l in melody[::2]:
    add(m-4,s+1.5,l,pan=0.55,amp=0.055,vib=5.1)
# rain: filtered noise, allowed to merge
rng=np.random.default_rng(14); noise=rng.standard_normal(len(t))
k=np.ones(400)/400; rain=np.convolve(noise,k,mode='same')*0.55
fade=np.minimum(1,t/4)*np.minimum(1,(dur-t)/5)
L+=rain*fade*0.5; R+=np.roll(rain,1200)*fade*0.5
mix=np.stack([L,R],axis=1); mix*=0.85/np.max(np.abs(mix))
with wave.open('second-sound-the-walk.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
    w.writeframes((mix*32767).astype('<i2').tobytes())
for sec in [3,20,35,50]:
    seg=mix[int(sec*sr):int((sec+2)*sr)]
    print(sec, round(float(np.sqrt((seg**2).mean())),3))
print('done', dur)
