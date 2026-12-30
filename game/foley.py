"""Mix a 24 s authorized stereo score with the aircraft and each course's gate cues."""
import argparse
import array
import json
import math
from pathlib import Path
import random
import subprocess
import sys
import wave

ROOT = Path(__file__).resolve().parents[1]

def gate_times(stage):
    code = """import {track,HZ} from './src/flight-sim.js';
    console.log(JSON.stringify(track(Number(process.argv[1])).gates.map(g=>g.tick/HZ)))"""
    times = json.loads(subprocess.check_output(
        ['node','--input-type=module','-e',code,str(stage)],cwd=ROOT))
    if not times or times!=sorted(times) or not 0<=times[0]<=times[-1]<24:
        raise ValueError('Expected ordered gate times within this film')
    return times

def mix(score,dest,stage):
    times=gate_times(stage)
    rng=random.Random(882)
    with wave.open(str(score)) as src:
        if (src.getframerate(),src.getnchannels(),src.getsampwidth(),src.getnframes())!=(48000,2,2,24*48000):
            raise ValueError('Expected a 24 s 48 kHz stereo PCM16 WAV')
        samples=array.array('h',src.readframes(src.getnframes()))
    if sys.byteorder!='little': samples.byteswap()
    low=body=air=0
    next_gate=0
    for n in range(len(samples)//2):
        t=n/48000
        noise=rng.uniform(-1,1)
        low+=.025*(noise-low)
        body+=.12*(noise-body)
        air+=.38*(noise-air)
        while next_gate<len(times)-1 and t>times[next_gate]+.5:
            next_gate+=1
        d=t-times[next_gate]
        gate=math.exp(-36*d*d) if abs(d)<.5 else 0
        engine=math.sin(t*515+1.6*math.sin(t*7))+math.sin(t*1031+2*math.sin(t*7))
        amp=1+.34*math.sin(t*2.4)
        fx=low*amp*.058+engine*.006+gate*(.282*low+.09*body+.017*air)
        for k in range(2):
            x=samples[n*2+k]*.88+fx*31800*(1+(2*k-1)*.31*math.sin(t*1.61))
            samples[n*2+k]=round(max(-31200,min(31200,x))*min(1,t/.01,(24-t)/.56))
    if sys.byteorder!='little': samples.byteswap()
    with dest.open('xb') as f, wave.open(f,'wb') as out:
        out.setparams((2,2,48000,0,'NONE','PCM'))
        out.writeframes(samples.tobytes())

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('score',type=Path)
    cli.add_argument('dest',type=Path)
    cli.add_argument('--stage',type=int,choices=[1,2,3],default=1)
    args=cli.parse_args()
    mix(args.score,args.dest,args.stage)
