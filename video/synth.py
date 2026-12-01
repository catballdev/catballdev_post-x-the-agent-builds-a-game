import wave
from pathlib import Path
import numpy as np
SR=48000; DUR=38.0; BPM=120; N=int(SR*DUR)
t=np.arange(N)/SR
beat=60/BPM
music=np.zeros(N,dtype=np.float32)
def add(start,dur,arr,gain=1.0):
    i=int(start*SR); n=min(len(arr),N-i)
    if n>0: music[i:i+n]+=arr[:n]*gain
for b in np.arange(0,DUR,beat):
    n=int(.18*SR); x=np.arange(n)/SR
    f=95*np.exp(-x*24)+38
    kick=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*20)
    add(b,.18,kick,.85)
for h in np.arange(0,DUR,beat/2):
    n=int(.045*SR); x=np.arange(n)/SR
    noise=np.random.default_rng(int(h*1000)+7).uniform(-1,1,n)
    hat=noise*np.exp(-x*70)
    add(h,.045,hat,.16)
notes=[0,7,12,19,12,7,24,19]
root=220
step=beat/2
for i,s in enumerate(np.arange(0,DUR,step)):
    n=int(step*SR); x=np.arange(n)/SR
    freq=root*2**(notes[i%len(notes)]/12)
    sq=np.sign(np.sin(2*np.pi*freq*x))
    env=np.minimum(1,x/.015)*np.exp(-x*2.4)
    add(s,step,sq*env,.13)
for i,s in enumerate(np.arange(0,DUR,beat)):
    n=int(beat*.9*SR); x=np.arange(n)/SR
    freq=55*2**(([0,0,5,7][i%4])/12)
    bass=np.sin(2*np.pi*freq*x)*np.exp(-x*1.4)
    add(s,beat*.9,bass,.22)
# soft side glow pad
for freq in (330,440,554.37):
    music += .035*np.sin(2*np.pi*freq*t + .7*np.sin(2*np.pi*.09*t))
# gentle limiter and fade edges
music=np.tanh(music*1.7)*.72
fade=int(.12*SR); music[:fade]*=np.linspace(0,1,fade); music[-fade:]*=np.linspace(1,0,fade)
stereo=np.column_stack([music, music*.92]).astype(np.float32)
pcm=np.int16(np.clip(stereo,-1,1)*32767)
out=Path(__file__).with_name('music.wav')
with wave.open(str(out),'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('wrote', out, DUR, 'seconds')
