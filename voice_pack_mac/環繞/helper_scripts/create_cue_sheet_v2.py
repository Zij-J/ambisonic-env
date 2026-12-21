"""Create a v2.0 cue sheet by updating only the repaired spatial directions."""
from pathlib import Path
import pymupdf

HERE=Path(__file__).resolve().parent
SOURCE=HERE.parent/'環繞音效表_v1.9.pdf'
OUTPUT=HERE.parent/'環繞音效表_v2.0.pdf'
FONT=Path(r'C:\Windows\Fonts\NotoSansTC-VF.ttf')
INK=(0.20,0.24,0.40)

def replace(page, old, new, size=8.5, height=21):
    hits=page.search_for(old)
    if not hits:
        raise RuntimeError(f'no match for {old!r}')
    r=pymupdf.Rect(hits[0])
    for hit in hits[1:]: r.include_rect(hit)
    # Clear only the original instruction line and the available vertical room
    # before that row's track chips. Existing diagrams and row rules stay intact.
    box=pymupdf.Rect(r.x0-0.5,r.y0-1,r.x1+4,r.y0+height)
    page.add_redact_annot(box,fill=(1,1,1),cross_out=False)
    page.apply_redactions(images=0,graphics=0,text=0)
    fit=pymupdf.Rect(r.x0,r.y0-0.2,548,r.y0+height-0.4)
    page.insert_textbox(fit,new,fontname='CueTC',fontfile=str(FONT),fontsize=size,
                        color=INK,lineheight=1.15,overlay=True)

def main():
    doc=pymupdf.open(SOURCE)
    for p in doc:
        p.insert_font(fontname='CueTC',fontfile=str(FONT))
    replace(doc[0],'夢境環繞音效表 v1.9','夢境環繞音效表 v2.0',size=16,height=27)
    replace(doc[0],'v1.9 改了什麼','v2.0 改了什麼',size=11,height=19)
    replace(doc[0],
        '兩個地方：結尾（4:43 之後）和 1:43–2:25 划船的水聲。其他的聲音一點都沒動，時間點也都一樣。',
        '實測後修正 01/02、16、03、20、11–14 的環繞移動；其他 cue 和時間不變。',size=8.5,height=17)
    replace(doc[0],
        '2. 在每一軌掛 plugdata，照下面的表移動聲音。',
        '2. 本次修正已 bake 進 16ch WAV；時間點與音軌編號依下表。',size=8.5,height=15)
    replace(doc[2],
        '01 從正前方慢慢退遠。02 從前面往兩側、背後鋪開，到 1:30 時包住整個人。',
        '01 從 F 平滑退到 B；02 從 F 左右對稱展開至 L/R，再合攏到 B。',size=8.3,height=20)
    replace(doc[2],
        '從腳邊四周往上升，1:36 蓋過頭頂。',
        '16 從 LF/LBR/LBL 低環升至上環，1:36 到 TOP；同段稍降 01 音量。',size=8.1,height=19)
    replace(doc[3],
        '10 在前方拉寬。20 在腳邊。',
        '10 維持前方拉寬；20 低環 LF/LBR/LBL 輕擦沙地（+5 dB）。',size=8.2,height=19)
    replace(doc[4],
        '03 從右邊耳朵旁突然出現。落沙從頭頂灑下來。',
        '03 在 204.5 秒到純 R；20 從 TOP 經上環、中環，落到低環。',size=8.2,height=19)
    replace(doc[4],
        '四首各佔一個方向，一起繞著頭轉，大約 4.5 秒一圈，越來越快。',
        '11–14 四軌相差 90°，約 4.4 秒一圈順時針；01 稍降避免遮蔽。',size=8.2,height=19)
    replace(doc[4],
        '全部從最外圈往中心縮。',
        '11–14 由水平外圈螺旋收束至上環與 TOP。',size=8.4,height=19)
    doc.set_metadata({'title':'夢境環繞音效表 v2.0','subject':'實測後修正的環繞音效 cue sheet'})
    doc.save(OUTPUT,garbage=4,deflate=True)
    print(OUTPUT)

if __name__=='__main__': main()
