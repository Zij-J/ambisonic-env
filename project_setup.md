Env: Windows 11

# For teammates
### pull repo
```
git lfs install
git lfs pull
```

### 安裝環境

1. 跑 Resolume Arena, plugdata (standalone app 與 vst), Reaper installers
2. plugdata 操控 Resolume Arena 特效:
   - Resolume Arena > Preferences > OSC > Input > 用 port `7000`
   - plugdata > 改 `resolume_ctrl` 參數即可
   - 更改要操控的對象:  
     Resolume Arena > Shortcuts > Edit OSC，紅底的都可以選，選影片可看到 `/composition/layers/1/clips/1/connect`，選影片其他參數可看到 `/composition/layers/1/clips/1/transport/position/behaviour/speed`
3. splat in plugdata
   - 把 spat5-pd-x64 移到喜歡的位置 e.g. `C:\Users\Public\Documents\plugdata\Extra\`
   - plugdata > Settings > Path > 把 `...\spat5-pd-x64\externals` 與 `...\spat5-pd-x64\patchers` 加入
4. Reaper > Splat 
    - 新增一個 TrackFX -> 


# For me

Steps
- Build Ambisonic Sound Environment 
  - V [plugdata](https://plugdata.org/) 操控 [Resolume Arena](https://resolume.com/download/)
    - ~~[loopmidi](https://www.tobias-erichsen.de/software/loopmidi.html) midi only, Resolume Arena must input with whole Audio~~
    - ~~[VoiceMeteer](https://vb-audio.com/Voicemeeter/) for FFT singal only~~
  - V [splat](https://forum.ircam.fr/projects/detail/spat/) in [plugdata](https://plugdata.org/) 
  - V Ambisonic in splat
  - Reaper -> splat
  - Graphical Interface for Ambisonic ([JYPAD](https://github.com/jinyaolin/JYPAD))

<!-- # Deprecated
plugdata 聲音 -> Resolume Arena FFT:
   1. plugdata > setting > 輸出裝置設為 `Voicemeeter Input (VB-Audio Voicemeeter VAIO)`
   2. VoiceMeeter 確認 Virtual Output 有聲音
   3. Resolume > Preferences > Audio >將輸入裝置設為 `Voicemeeter Output B1 (VB-Audio Voicemeeter VAIO)`；`External Audio FFT Input` 開啟為第 1 個輸入通道。 -->
