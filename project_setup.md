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
3. spat in plugdata
   - 把 spat5-pd-x64 移到喜歡的位置 e.g. `C:\Users\Public\Documents\plugdata\Extra\`
   - plugdata > Settings > Path > 把 `...\spat5-pd-x64\externals` 與 `...\spat5-pd-x64\patchers` 加入
4. Reaper > ToscA > plugdata (Spat)
   - 解壓 `ToscA-0.9.0-win\x64\vst\ToscA.dll` 到 VST 路徑如 `C:\Program Files\Common Files\VST2`
   - Reaper > 新增 Track > `FX` > `VST: ToscA (IRCAM)`。
   - ToscA 介面 >  `mapping file` > `load...` 選擇 `mapping_with_dist.xml`
   - Reaper Track 的 `Trim`>  `azim`, `elev`,  `dist` 的 `Activate` 與 `Visible` > 可在時間軸按住 ctrl 繪製位置變化
   - 如果 plugdata 會閃退: puredata > `Tools` > `Find Externals ...` > 搜尋 `ELSE`, 下載 (如果需要手動安裝，記得將安裝位置放入 puredata > Files > `Edit Perferences` > Path)
5. JYPad
6. Reaper 環繞音效表音效聲音 > plugdata
7. 多軌環繞音效

# For me

Steps
- Build Ambisonic Sound Environment 
  - V [plugdata](https://plugdata.org/) 操控 [Resolume Arena](https://resolume.com/download/)
    - ~~[loopmidi](https://www.tobias-erichsen.de/software/loopmidi.html) midi only, Resolume Arena must input with whole Audio~~
    - ~~[VoiceMeteer](https://vb-audio.com/Voicemeeter/) for FFT singal only~~
  - V [spat](https://forum.ircam.fr/projects/detail/spat/) in [plugdata](https://plugdata.org/) 
  - V Ambisonic in splat
  - Reaper -> spat
    - spat 不能用在 plugdata vst verion 
      - encoder, decoder module 需要 pd.dll, 但 pd.dll 只能在 standalone app 開啟 (不然會 crash)
    - 改用 [ToscA](https://forum.ircam.fr/projects/detail/tosca/)
      - 播放 Reaper 時，ToscA 的 `output port` 綠燈會閃爍並送出 `/1/azim <value>`、`/1/elev <value>` 至 `127.0.0.1:4002`
  - Graphical Interface for Ambisonic ([JYPAD](https://github.com/jinyaolin/JYPAD))

<!-- # Deprecated
plugdata 聲音 -> Resolume Arena FFT:
   1. plugdata > setting > 輸出裝置設為 `Voicemeeter Input (VB-Audio Voicemeeter VAIO)`
   2. VoiceMeeter 確認 Virtual Output 有聲音
   3. Resolume > Preferences > Audio >將輸入裝置設為 `Voicemeeter Output B1 (VB-Audio Voicemeeter VAIO)`；`External Audio FFT Input` 開啟為第 1 個輸入通道。 -->
