"""Stream and verify 16-channel deliverables and the additive invariant."""
import subprocess, shutil, struct, math, tempfile, wave
from pathlib import Path
import importlib.util
HERE=Path(__file__).resolve().parent
FILES=[HERE/'環繞主體_DJ版_16ch.wav',HERE/'環繞主體_完整_16ch.wav',HERE/'球1_預設路線_16ch.wav',HERE/'球2_預設路線_16ch.wav']
FF=shutil.which('ffmpeg') or 'ffmpeg'; RATE=48000; CH=16; BLOCK=48000
def stream(p):
    return subprocess.Popen([FF,'-nostdin','-v','error','-i',str(p),'-f','f32le','-acodec','pcm_f32le','-ar',str(RATE),'-ac','16','pipe:1'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
def check_panner():
    spec=importlib.util.spec_from_file_location('spatial_fix',HERE/'fix_spatial_motion.py')
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    for az,el,idx in [(0,0,0),(90,0,2),(180,0,4),(120,-10,14),(0,90,12)]:
        w=mod.weights(az,el)
        if abs(sum(x*x for x in w)-1)>1e-9 or w[idx]<.999999:
            raise SystemExit(f'panner anchor failed at az={az}, el={el}')
    horizontal=mod.weights(45,0)
    if any(abs(horizontal[i])>1e-12 for i in (8,9,10,11,12,13,14,15)):
        raise SystemExit('horizontal route leaked into vertical/lower rings')
    print('panner anchors=F/R/B/LBR/TOP passed; horizontal ring isolation passed')
def main():
    check_panner()
    expected=round(300.17*RATE)
    for p in FILES:
        with wave.open(str(p),'rb') as w:
            spec=(w.getframerate(),w.getnchannels(),w.getsampwidth(),w.getnframes())
        if spec!=(RATE,CH,3,expected):
            raise SystemExit(f'bad WAV header for {p.name}: {spec}')
    peak=0.; err=0.; frames=0
    with tempfile.TemporaryDirectory() as td:
        raws=[]
        for i,p in enumerate(FILES):
            q=Path(td)/f'{i}.f32'
            with q.open('wb') as out:
                proc=stream(p)
                shutil.copyfileobj(proc.stdout,out,1024*1024)
                if proc.wait()!=0: raise RuntimeError('ffmpeg decode failed')
            raws.append(q)
        fs=[p.open('rb') for p in raws]
        try:
          while True:
            chunks=[f.read(BLOCK*CH*4) for f in fs]
            if not chunks[0]: break
            m=min(map(len,chunks)); m-=m%4
            if any(len(x)<m for x in chunks): raise RuntimeError('unequal audio lengths')
            vals=[struct.iter_unpack('<f',x[:m]) for x in chunks]
            for (d,),(f,),(b1,),(b2,) in zip(*vals):
                peak=max(peak,abs(d),abs(f))
                err=max(err,abs(f-(d+b1+b2)))
            frames+=m//(4*CH)
        finally:
            for f in fs: f.close()
    print(f'frames={frames} duration={frames/RATE:.5f}s peak={peak:.9f} max_sum_error={err:.9g}')
    if frames!=expected: raise SystemExit('wrong frame count')
    if peak>=1: raise SystemExit('clipping')
    if err>=1e-5: raise SystemExit('additive invariant failed')
if __name__=='__main__': main()
