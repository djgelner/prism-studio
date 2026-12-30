"""Layer a breeze, motor vibration and gate pass sounds onto the original score."""
import array,random,math,wave,sys
from pathlib import Path
rng=random.Random(882)
with wave.open(sys.argv[1]) as src:
 assert (src.getframerate(),src.getnchannels(),src.getsampwidth(),src.getnframes())==(48000,2,2,24*48000)
 samples=array.array('h',src.readframes(src.getnframes()))
low=body=air=0
for n in range(len(samples)//2):
 t=n/48000
 noise=rng.uniform(-1,1)
 low+=.025*(noise-low);body+=.12*(noise-body);air+=.38*(noise-air)
 d=((t-.5+1)%2)-1
 gate=math.exp(-36*d*d) if 2<t<21 else 0
 engine=math.sin(t*515+1.6*math.sin(t*7))+math.sin(t*1031+2*math.sin(t*7))
 amp=1+.34*math.sin(t*2.4)
 fx=low*amp*.058+engine*.006+gate*(.282*low+.09*body+.017*air)
 for k in range(2):
  x=samples[n*2+k]*.88+fx*31800*(1+(2*k-1)*.31*math.sin(t*1.61))
  samples[n*2+k]=round(max(-31200,min(31200,x))*min(1,t/.01,(24-t)/.56))
with wave.open(sys.argv[2],'wb') as out:
 out.setparams((2,2,48000,0,'NONE','PCM'));out.writeframes(samples.tobytes())
