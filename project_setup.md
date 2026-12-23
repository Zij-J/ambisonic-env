Env: Windows 11

# For teammates

main_ctrl


### clone repo
```
git clone --recurse-submodules https://github.com/Zij-J/ambisonic-env.git

git lfs install
git lfs pull
```

### 安裝環境

1. 跑 Resolume Arena, plugdata (standalone app 與 vst), Voicemeeter, Reaper installers
2. 以系統管理員執行 `set_env.bat`，它會:
   - 解壓 `ToscA-0.9.0-win\x64\vst\ToscA.dll` 到 VST 路徑 `C:\Program Files\Common Files\VST3`
   - 編譯 JYPAD 並放到 VST 路徑

3. plugdata 操控 Resolume Arena 特效:
   - Resolume Arena > Preferences > OSC > Input > 用 port `7000`
   - plugdata > 改 `resolume_ctrl` 參數即可
   - 更改要操控的對象:  
     Resolume Arena > Shortcuts > Edit OSC，紅底的都可以選，選影片可看到 `/composition/layers/1/clips/1/connect`，選影片其他參數可看到 `/composition/layers/1/clips/1/transport/position/behaviour/speed`
4. spat in plugdata
   - 把 spat5-pd-x64 移到喜歡的位置 e.g. `C:\Users\Public\Documents\plugdata\Extra\`
   - plugdata > Settings > Path > 把 `...\spat5-pd-x64\externals` 與 `...\spat5-pd-x64\patchers` 加入
5. JYPad > plugdata (Spat)
    - 開 `bgm_with_ambisonic.rpp`
    - 選擇 / 新增 track > `FX` > 選 JYPAD 開啟
    - 操控：
      - **雙擊**：切換球體的 Recording 狀態
      - **右鍵**：開啟右鍵選單 (Edit, Delete, Mute, Solo, Clear Events)
    - Convention:
      - 單數球控制 `xy` (水平位置)
      - 雙數球控制 `z` (垂直位置)
      - 我在 `.pd` 暫時設定球半徑為 5 公尺
6. Reaper 環繞音效表播放 > plugdata > Arena 播放
    - **暫停不會同步，請按停止鍵**
    - **更改播放中的 Playhead 不會同步**
7. Reaper 環繞音效表音效聲音 > Voice Meteer (win) / Blackhole (mac) > plugdata
    - 開 Voice Meteer 
    - Reaper > Options > Perference > Audio > Device
      - Audio System: ASIO
      - ASIO Driver: `VoiceMeteer Virtural ASIO`
    - 每個音效 Track 的方格子:
      - master track: delete  Output
      - 音效 track: 
        - 取消 Master send channel from/to
        - Add new Hardware Output 選 VA-VAIO 1 或 2...
    - Plugdata > Setting > Audio > Audio  Input 選 `VoiceMeteer Out B1`, 剛剛有多少 Output 就更新 Channel 數
      - `adc 1 2 3` 輸出即可對應 VA-VAIO 1, 2, 3

### 最終版

Reaper: Options → Show REAPER resource path > 把 ring_panner_16ch.jsfx 放進 REAPER 的 Effects 資料夾

最終科教館 setup:   
1. `夢境_環繞_LiveMix.rpp` > render 成 16 channel `voice_pack_mac\prebaked_mix\環繞主體_完整_16ch.wav` 放入 `夢境_環繞.rpp`   
2. `夢境_環繞.rpp` (含 main_ctrl.pd 等 plugdata) + `環繞\環繞_64聲道_LiveMix.pd` 來播放

在 windows 可以直接用 `夢境_環繞_LiveMix.rpp` + VoiceMeeter +  `環繞\環繞_64聲道_LiveMix.pd` 播放，測試 Mix 結果

# For me

Steps
- Build Ambisonic Sound Environment 
  - V [plugdata](https://plugdata.org/) 操控 [Resolume Arena](https://resolume.com/download/)
    - ~~[loopmidi](https://www.tobias-erichsen.de/software/loopmidi.html) midi only, Resolume Arena must input with whole Audio~~
    - ~~[VoiceMeteer](https://vb-audio.com/Voicemeeter/) for FFT singal only~~
    - save file location: `C:\Users\<username>\Documents\Resolume Arena\Compositions`
    - 改輸出解析度: Composition > Setting > Save 
    - ctrl + shift + d 關閉輸出
  - V [spat](https://forum.ircam.fr/projects/detail/spat/) in [plugdata](https://plugdata.org/) 
  - V Ambisonic in splat
  - V Reaper -> spat
    - spat 不能用在 plugdata vst verion 
      - encoder, decoder module 需要 pd.dll, 但 pd.dll 只能在 standalone app 開啟 (不然會 crash)
    - 改用 [ToscA](https://forum.ircam.fr/projects/detail/tosca/)
      - 播放 Reaper 時，ToscA 的 `output port` 綠燈會閃爍並送出 `/1/azim <value>`、`/1/elev <value>` 至 `127.0.0.1:4002`
    - 發現 JYPAD 就好
  - V Graphical Interface for Ambisonic ([JYPAD](https://github.com/jinyaolin/JYPAD))
    - `git submodule add https://github.com/jinyaolin/JYPAD`
    - `git submodule update --init --recursive`

### 繼承組員
~~VoiceMeeter > pure data (input 改 64 channel)~~ VoiceMeeter Virtual Output 只能輸出 2 Channel
- reaper 增加 hardware output 時，選 VM VAIO 1 / VM VAIO 2，再讓 input channel 從 1-2 -> 1-16 即可有 16 channel output

聲音是 pre-baked 好的, 16 channel .wav file:   
- Bake in Reaper: File > Render → Source 選 Selected tracks (stems) → Channels 設 16 輸出成 WAV
  - 只有 8 channel? 那個是可以輸入數字的，手動輸入 16 即可   

- 測試: `環繞_64聲道_16ch離線測試.pd` 播放 
  - pure data 的 Media > Audio Setting > Output Device 要選對
  - Input 是 WAV，不用調整

<!-- # Deprecated
plugdata 聲音 -> Resolume Arena FFT:
   1. plugdata > setting > 輸出裝置設為 `Voicemeeter Input (VB-Audio Voicemeeter VAIO)`
   2. VoiceMeeter 確認 Virtual Output 有聲音
   3. Resolume > Preferences > Audio >將輸入裝置設為 `Voicemeeter Output B1 (VB-Audio Voicemeeter VAIO)`；`External Audio FFT Input` 開啟為第 1 個輸入通道。 

1. Reaper > ToscA > plugdata (Spat)
   - Reaper > 新增 Track > `FX` > `VST: ToscA (IRCAM)`。
   - ToscA 介面 >  `mapping file` > `load...` 選擇 `mapping_with_dist.xml`
   - Reaper Track 的 `Trim`>  `azim`, `elev`,  `dist` 的 `Activate` 與 `Visible` > 可在時間軸按住 ctrl 繪製位置變化
   - 如果 plugdata 會閃退: puredata > `Tools` > `Find Externals ...` > 搜尋 `ELSE`, 下載 (如果需要手動安裝，記得將安裝位置放入 puredata > Files > `Edit Perferences` > Path)



9.  Reaper track 音訊 > ambisonic FOA encoder by GPT-6
       - 安裝 Reaper 時包含 ReaRoute，然後在 Reaper 與 plugdata standalone 的 audio device 都選擇 `ReaRoute ASIO`
       - Reaper 的目標 track 經 Master 輸出至 ReaRoute channels 1/2
       - plugdata 開啟 audio input channels 1/2 並啟用 DSP；`ambisonic_foa_encoder.pd` 會將左右聲道混成一個空間音源
       - 以 ReaRoute channels 1/2 將音訊送進 patch；不要把 plugdata 的處理後輸出再路由回 Reaper 的輸入，避免回授

   -->
