"""Estimate each target stem's embedded per-channel contribution by regression."""
import subprocess, shutil, struct, math
from pathlib import Path
HERE=Path(__file__).resolve().parent; STEM=HERE.parent/'音軌'; FF=shutil.which('ffmpeg') or 'ffmpeg'; RATE=48000
NAMES={1:'01 老師_原音',2:'02 老師_回音',3:'03 老師_突然大聲',16:'16 水',20:'20 沙',11:'11 崩壞_MoonRiver',12:'12 崩壞_FlyMe',13:'13 崩壞_老唱片',14:'14 崩壞_收音機'}
def dec(p,a,b,ch):
    x=subprocess.run([FF,'-nostdin','-v','error','-ss',str(a),'-i',str(p),'-t',str(b-a),'-f','f32le','-acodec','pcm_f32le','-ar',str(RATE),'-ac',str(ch),'pipe:1'],stdout=subprocess.PIPE,check=True).stdout
    return struct.iter_unpack('<'+'f'*ch,x)
def main():
  for tr, times in {1:[20,35,50,65,80,89],2:[20,35,50,65,80,89],16:[90,91,92,93,94,95],3:[204.2,204.6,205,205.5],20:[193.5,194,195,206.4,206.8,207.2,208],11:[243.7,244.5,245.3,246.1,246.9,247.7,250.5,251.3,252.1,252.9,253.7,254.3],12:[243.7,244.5,245.3,246.1,246.9,247.7,250.5,251.3,252.1,252.9,253.7,254.3],13:[243.7,244.5,245.3,246.1,246.9,247.7,250.5,251.3,252.1,252.9,253.7,254.3],14:[243.7,244.5,245.3,246.1,246.9,247.7,250.5,251.3,252.1,252.9,253.7,254.3]}.items():
    print('\nTRACK',tr)
    for a in times:
      s=dec(STEM/(NAMES[tr]+'.flac'),a,a+0.5,2); y=dec(HERE/'環繞主體_DJ版_16ch.wav',a,a+0.5,16); dots=[0.]*16; xx=0.
      for (l,r),chs in zip(s,y):
        m=(l+r)*.5; xx+=m*m
        for c,v in enumerate(chs): dots[c]+=m*v
      p=[x/xx if xx else 0 for x in dots]; c=max(range(16),key=lambda i:abs(p[i]))
      print(f'{a:.1f}s peak_ch={c+1} coef={p[c]:.3f} top={p[12]:.3f} F={p[0]:.3f} B={p[4]:.3f} R={p[2]:.3f} LF={p[13]:.3f}')
if __name__=='__main__': main()
