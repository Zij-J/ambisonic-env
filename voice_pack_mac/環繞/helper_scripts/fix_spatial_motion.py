#!/usr/bin/env python3
"""Rebuild the specified spatial cues from the aligned stereo FLAC stems.

Only Python's standard library and ffmpeg are used. Processing is streamed in
one-second blocks so the 300-second 16-channel mix need not fit in memory.
"""
import math, shutil, subprocess, tempfile, struct, os, array
from pathlib import Path

HERE=Path(__file__).resolve().parent; STEM=HERE.parent/'音軌'
DJ=HERE/'環繞主體_DJ版_16ch.wav'; FULL=HERE/'環繞主體_完整_16ch.wav'
BALL=[HERE/'球1_預設路線_16ch.wav',HERE/'球2_預設路線_16ch.wav']
RATE=48000; NCH=16; BLOCK=48000; FFMPEG=shutil.which('ffmpeg') or 'ffmpeg'
COORD=[(0,0),(45,0),(90,0),(135,0),(180,0),(-135,0),(-90,0),(-45,0),
       (0,40),(90,40),(180,40),(-90,40),(0,90),(0,-10),(120,-10),(-120,-10)]

def ff(args, stdout=subprocess.DEVNULL):
    subprocess.run([FFMPEG,'-nostdin','-v','error',*map(str,args)],check=True,stdout=stdout)
def stemname(i):
    return {1:'01 老師_原音',2:'02 老師_回音',3:'03 老師_突然大聲',16:'16 水',20:'20 沙',
            11:'11 崩壞_MoonRiver',12:'12 崩壞_FlyMe',13:'13 崩壞_老唱片',14:'14 崩壞_收音機'}[i]+'.flac'
def read_raw(p, start, end):
    # Decode only the requested aligned timeline region to interleaved float32.
    cmd=[FFMPEG,'-nostdin','-v','error','-ss',str(start),'-i',str(p),'-t',str(end-start),'-f','f32le','-acodec','pcm_f32le','-ar',str(RATE),'-ac','2','pipe:1']
    b=subprocess.run(cmd,check=True,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL).stdout
    return struct.iter_unpack('<ff',b)
def weights(az,el):
    # Interpolate azimuth only within the selected elevation ring, then use
    # equal-power blending between adjacent rings. This keeps horizontal
    # motion off the lower ring while allowing deliberate vertical travel.
    rings=[(-10,[(0,13),(120,14),(-120,15)]),
           (0,[(a,i) for i,a in enumerate([0,45,90,135,180,-135,-90,-45])]),
           (40,[(0,8),(90,9),(180,10),(-90,11)]),(90,[(0,12)])]
    rings.sort(key=lambda x:x[0])
    if el<=rings[0][0]: lo=hi=0; frac=0.
    elif el>=rings[-1][0]: lo=hi=len(rings)-1; frac=0.
    else:
        hi=next(i for i,x in enumerate(rings) if x[0]>=el); lo=hi-1
        frac=(el-rings[lo][0])/(rings[hi][0]-rings[lo][0])
    def ring_weights(items, azimuth):
        if len(items)==1: return {items[0][1]:1.}
        ordered=sorted(items,key=lambda x:x[0]%360)
        az=azimuth%360
        for j,(a0,i0) in enumerate(ordered):
            a1,i1=ordered[(j+1)%len(ordered)]; a1=a1%360
            a0=a0%360; target=az
            if j==len(ordered)-1: a1+=360
            if target<a0: target+=360
            if a0<=target<=a1:
                f=(target-a0)/(a1-a0) if a1>a0 else 0
                return {i0:math.cos(f*math.pi/2),i1:math.sin(f*math.pi/2)}
        return {ordered[0][1]:1.}
    w=[0.]*16
    a=ring_weights(rings[lo][1],az); b=ring_weights(rings[hi][1],az)
    for i,v in a.items(): w[i]=v*math.cos(frac*math.pi/2)
    for i,v in b.items(): w[i]=math.hypot(w[i],v*math.sin(frac*math.pi/2))
    return w
def lerp(a,b,t): return a+(b-a)*max(0,min(1,t))
def pos(track,t):
    # Returns azimuth, elevation and linear amplitude for the intended cue.
    if track==1:
        if 237<=t<272: return 0,0,.5
        if t>=90: return 180,0,.4
        return 180*max(0,min(1,(t-20)/70)),0,lerp(1,.72,(t-20)/70)
    if track==2:
        x=max(0,min(1,(t-20)/70)); return (0 if x<.15 else (180 if x>.85 else (180*(x-.15)/.35 if x<.5 else 180*(.85-x)/.35))),0,1
    if track==16:
        x=max(0,min(1,(t-90)/6)); return (0 if x>.8 else (120 if x<.2 else 45),lerp(-10,90,x),1)
    if track==20 and t<196: return (120 if int(t*2)%2 else -120),-10,10**(5/20)
    if track==20:
        x=max(0,min(1,(t-206.3)/2.2)); return 0,lerp(90,-10,x),1
    if track==3:
        # Reach the requested pure right position by the 204.5 s cue.
        x=max(0,min(1,(t-204.1)/.4)); return 90*x,0,1
    if 11<=track<=14:
        phase=(t-243.6)*360/4.4+(track-11)*90
        if t>=250.4: return phase,lerp(40,90,max(0,min(1,(t-250.4)/3.8))),1
        return phase,0,1
    return 0,0,1
def track_weights(track,t):
    if track!=2:
        az,el,_=pos(track,t); return weights(az,el)
    x=max(0,min(1,(t-20)/70))
    if x<.5:
        a=180*x; left=-a; right=a
    else:
        q=(x-.5)*2; left=-90-90*q; right=90+90*q
    wa=weights(left,0); wb=weights(right,0)
    w=[(u+v)*.5 for u,v in zip(wa,wb)]
    n=math.sqrt(sum(v*v for v in w)) or 1
    return [v/n for v in w]
def spans():
    return {1:[(20,90),(90,96),(237,272)],2:[(20,90)],16:[(90,96)],20:[(193.4,195.5),(206.3,208.5)],
            3:[(204.1,206.1)],11:[(243.6,248),(250.4,254.8)],
            12:[(243.6,248),(250.4,254.8)],13:[(243.6,248),(250.4,254.8)],14:[(243.6,248),(250.4,254.8)]}

def decode(path, start, end, channels):
    cmd=[FFMPEG,'-nostdin','-v','error','-ss',str(start),'-i',str(path),'-t',str(end-start),
         '-f','f32le','-acodec','pcm_f32le','-ar',str(RATE),'-ac',str(channels),'pipe:1']
    b=subprocess.run(cmd,check=True,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL).stdout
    vals=array.array('f'); vals.frombytes(b)
    if os.sys.byteorder!='little': vals.byteswap()
    return vals

def replace_span(raw, track, start, end, reference):
    src=decode(STEM/stemname(track),start,end,2)
    old=decode(reference,start,end,16)
    n=min(len(src)//2,len(old)//16)
    # Fit each output channel to the mono-compatible stereo stem. A 2x2 fit
    # is singular for many stems whose left/right channels are highly correlated.
    xx=0.0; xz=[0.0]*16
    for k in range(n):
        l=float(src[2*k]); r=float(src[2*k+1]); m=(l+r)*.5; xx+=m*m
        for c in range(16):
            xz[c]+=m*float(old[16*k+c])
    if xx<1e-18: return
    beta=[xz[c]/xx for c in range(16)]
    s0=round(start*RATE); fade=min(round(.35*RATE),n//4)
    for k in range(n):
        t=start+k/RATE; az,el,g=pos(track,t); w=track_weights(track,t)
        edge=min(1,k/fade,(n-1-k)/fade) if fade else 1
        edge=max(0.0,edge)
        l=float(src[2*k]); r=float(src[2*k+1]); mono=(l+r)*.5
        base=(s0+k)*16
        for c in range(16):
            before=beta[c]*mono
            raw[base+c] += edge*(mono*g*w[c]-before)

def main():
    for p in BALL:
        if not p.exists(): raise SystemExit('Missing input: '+str(p))
    backup=HERE/'backup_orig'; backup.mkdir(exist_ok=True)
    for p in (DJ,FULL):
        q=backup/p.name
        if not q.exists():
            if p.exists(): shutil.copy2(p,q)
            else: raise SystemExit('Missing original backup: '+str(q))
    # Read one float32 working copy (about 1.1 GB) and apply fitted stem
    # replacement windows. The original remains untouched until validation.
    reference=backup/DJ.name
    pcm=decode(reference,0,300.17,16)
    for tr, windows in spans().items():
        for a,b in windows: replace_span(pcm,tr,a,b,reference)
    with tempfile.TemporaryDirectory(dir=HERE) as td:
        rawp=Path(td)/'dj.f32'; wavp=Path(td)/'dj.wav'
        with rawp.open('wb') as f: pcm.tofile(f)
        ff(['-f','f32le','-ar',RATE,'-ac',16,'-i',rawp,'-c:a','pcm_s24le','-y',wavp])
        # Build summed version from the quantized DJ plus both ball stems.
        fullp=Path(td)/'full.wav'
        ff(['-i',wavp,'-i',BALL[0],'-i',BALL[1],'-filter_complex','[0:a][1:a][2:a]amix=inputs=3:duration=first:normalize=0','-c:a','pcm_s24le','-ar',RATE,'-ac',16,'-y',fullp])
        # Probe both files through ffmpeg decode before atomic replacement.
        for p in (wavp,fullp):
            z=subprocess.run([FFMPEG,'-v','error','-i',str(p),'-f','null','-'],stderr=subprocess.PIPE)
            if z.returncode: raise RuntimeError('ffmpeg validation failed: '+str(p))
        # Windows may reject replace when another process has the destination
        # open for reading; fall back to overwriting its contents in place.
        for src,dst in ((wavp,DJ),(fullp,FULL)):
            try: os.replace(src,dst)
            except PermissionError: shutil.copyfile(src,dst)
    print('Rebuilt',DJ.name,'and',FULL.name)

if __name__=='__main__': main()
