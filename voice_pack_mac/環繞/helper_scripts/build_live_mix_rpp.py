#!/usr/bin/env python3
"""Build a separate REAPER live-mix project from the existing 27 FLAC tracks.

The source RPP is read only. Folder routing is used for eight live fader buses;
each source track gets the 16-channel JSFX panner and cue-sheet parameter lanes.
"""
from __future__ import annotations

import re
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
PROJECT_DIR = HERE.parent
SOURCE = PROJECT_DIR / "夢境_環繞.rpp"
OUTPUT = PROJECT_DIR / "夢境_環繞_LiveMix.rpp"
JSFX = HERE / "jsfx" / "ring_panner_16ch.jsfx"

GROUPS = [
    ("GRP 01 老師人聲", ["01 老師_原音", "03 老師_突然大聲"]),
    ("GRP 02 老師回音與教室底噪", ["02 老師_回音", "04 教室底噪"]),
    ("GRP 03 音樂_人聲", ["06 MoonRiver_人聲", "08 FlyMe_人聲"]),
    ("GRP 04 音樂_伴奏與鋼琴", ["07 MoonRiver_伴奏", "09 FlyMe_伴奏", "10 德布西_鋼琴"]),
    ("GRP 05 崩壞四軌", ["11 崩壞_MoonRiver", "12 崩壞_FlyMe", "13 崩壞_老唱片", "14 崩壞_收音機"]),
    ("GRP 06 自然與黑膠環境音", ["15 黑膠雜訊", "16 水", "17 風", "20 沙"]),
    ("GRP 07 點狀與衝擊音效", ["05 音樂盒", "18 親親", "19 鈴聲", "21 碎裂撞擊", "22 爆炸與醒來", "23 驚醒_一震"]),
    ("GRP 08 結尾遊戲音效", ["24 切換視窗", "25 遊戲_按鍵", "26 遊戲_撿河燈", "27 遊戲_音樂"]),
]
BALL_TRACKS = [
    ("球1 預設路線", "環繞/球1_預設路線_16ch.wav"),
    ("球2 預設路線", "環繞/球2_預設路線_16ch.wav"),
]

# Points are (seconds, azimuth, elevation, spread, gain_db, stereo_width).
# Cue times are transcribed from the v2.0 plan table; intermediate points make
# the transitions continuous and leave the rest of each track at the default.
def az_wrap(degrees: float) -> float:
    return (degrees + 180) % 360 - 180


def clockwise_orbit(start: float, duration: float, phase: float = 0, elevation: float = 0):
    """Quarter-turn points with a near-instant jump across the ±180 seam."""
    points = [(start, az_wrap(phase), elevation, 0, 0, 0)]
    for quarter in range(1, 5):
        t = start + duration * quarter / 4
        raw = phase + 90 * quarter
        value = az_wrap(raw)
        if raw % 360 == 180:
            points.extend([(t, 180, elevation, 0, 0, 0), (t+0.0001, -180, elevation, 0, 0, 0)])
        else:
            points.append((t, value, elevation, 0, 0, 0))
    return points


def rising_spiral(start: float, duration: float, phase: float = 0, period: float = 4.4):
    """Keep the 4.4 s clockwise orbit going while the sound rises to TOP."""
    end = start + duration
    points = [(start, az_wrap(phase), 40, 0, 0, 0)]
    quarter = 1
    while start + period * quarter / 4 < end:
        t = start + period * quarter / 4
        raw = phase + 90 * quarter
        elevation = 40 + 50 * (t - start) / duration
        if raw % 360 == 180:
            points.extend([(t, 180, elevation, 0, 0, 0),
                           (t + 0.0001, -180, elevation, 0, 0, 0)])
        else:
            points.append((t, az_wrap(raw), elevation, 0, 0, 0))
        quarter += 1
    raw_end = phase + 360 * duration / period
    points.append((end, az_wrap(raw_end), 90, 0, 0, 0))
    return points


def clockwise_segment(start: float, duration: float, phase: float = 0,
                      elevation: float = 0, period: float = 4.4):
    """Continue an orbit from a preceding point at the same angular speed."""
    end = start + duration
    points = []
    quarter = 1
    while start + period * quarter / 4 < end:
        t = start + period * quarter / 4
        raw = phase + 90 * quarter
        if raw % 360 == 180:
            points.extend([(t, 180, elevation, 0, 0, 0),
                           (t + 0.0001, -180, elevation, 0, 0, 0)])
        else:
            points.append((t, az_wrap(raw), elevation, 0, 0, 0))
        quarter += 1
    raw_end = phase + 360 * duration / period
    points.append((end, az_wrap(raw_end), elevation, 0, 0, 0))
    return points


def stepped_azimuth(events: list[float], angles: list[float], lead: float = 0.06):
    """Set one stable pan per transient, switching shortly before each hit."""
    if len(events) != len(angles) or not events:
        raise ValueError("Event times and azimuths must have equal non-zero lengths")
    points = [(events[0]-lead, angles[0], 0, 0, 0, 0)]
    for event, previous, angle in zip(events[1:], angles, angles[1:]):
        t = event-lead
        points.extend([(t, previous, 0, 0, 0, 0),
                       (t+0.0001, angle, 0, 0, 0, 0)])
    return points


CUES = {
    "01 老師_原音": [(0,0,0,0,0,0),(20,0,0,0,0,0),(90,180,0,0,-2.85,0),(90.35,180,0,0,-8,0),(95.65,180,0,0,-8,0),(96,0,0,0,0,0),(131,0,0,0,0,0),(237,0,0,0,-6,0),(272,0,0,0,-6,0),(290,0,0,0,0,0)],
    "02 老師_回音": [(20,0,0,0,0,0),(30,0,0,0,0,25.7142857),(55,0,0,0,0,90),(90,0,0,0,0,180),(270.64,0,0,0,0,180),(270.6401,0,0,0,0,0),(270.7,0,0,0,0,0),(273.3,0,0,0,0,25.7142857),(279.9,0,0,0,0,90),(289.1,0,0,0,0,180)],
    "03 老師_突然大聲": [(204.1,0,0,0,0,0),(204.5,90,0,0,0,0),(237.44,-90,0,0,0,0),(238.94,-90,0,0,0,0),(238.9401,90,0,0,0,0),(240.34,90,0,0,0,0),(240.3401,0,0,1,0,0)],
    "04 教室底噪": [(0,0,0,1,0,0),(283,0,0,1,0,0),(289.1,0,0,1,0,0)],
    "05 音樂盒": [(68.9,-135,0,0,0,0),(76.4,135,0,0,0,0),(84.7,0,90,0,0,0),(270.7,180,0,0,0,0)],
    "06 MoonRiver_人聲": [(102,0,40,0,0,0),(135.9,180,40,0,0,0),(140,0,40,0,0,0)],
    "07 MoonRiver_伴奏": [(106,0,0,0,0,120),(135.9,0,0,0,0,120),(140,0,0,0,0,0)],
    "08 FlyMe_人聲": [(147.4,0,0,0,-6,0),(153.14,0,0,1,0,0),(154.94,0,0,1,0,0),(154.9401,0,0,0,0,0),(155,0,0,0,0,0)],
    "09 FlyMe_伴奏": [(147.4,0,0,0,-6,0),(153.2,0,0,1,0,0),*clockwise_orbit(155,11)],
    "10 德布西_鋼琴": [(186.9,0,0,0,0,45)],
    **{f"{i:02d} 崩壞_{n}": [*clockwise_orbit(243.6,4.4,(i-11)*90),*clockwise_segment(248.0,2.3999,(i-11)*90),*rising_spiral(250.4,3.8,(i-11)*90+360*(250.4-243.6)/4.4)] for i,n in [(11,"MoonRiver"),(12,"FlyMe"),(13,"老唱片"),(14,"收音機")]},
    "15 黑膠雜訊": [(99.74,0,0,0,0,0),(99.94,0,0,0,0,0),(99.9401,0,0,1,0,0),(147.34,0,0,0,0,0)],
    "16 水": [(90,120,-10,0,0,0),(91.1999,120,9.998333,0,0,0),(91.2,45,10,0,0,0),(94.8,45,70,0,0,0),(94.8001,0,70.001667,0,0,0),(96,0,90,0,0,0),(106,0,-10,0,0,90)],
    "17 風": [(146.5,180,-10,0,0,0),(153.2,0,40,0,0,0),(166,180,40,0,0,0)],
    "18 親親": [(183.8,0,0,0,0,0),(184.35,0,0,1,0,0)],
    "19 鈴聲": [(137.6,-90,0,0,0,0),(140,90,0,0,0,0),(142,-90,0,0,0,0),
                 *stepped_azimuth([209.31,209.645,209.985,210.330,210.670,211.010,
                                   211.345,211.685,212.030,212.370,212.710,213.050],
                                  [0,30,60,90,120,150,180,-150,-120,-90,-60,-30]),
                 (230.9,0,0,0,0,0)],
    "20 沙": [(193.4,-120,-10,0,5,0),(193.5,-120,-10,0,5,0),(193.5001,120,-10,0,5,0),(194,120,-10,0,5,0),(194.0001,-120,-10,0,5,0),(194.5,-120,-10,0,5,0),(194.5001,120,-10,0,5,0),(195,120,-10,0,5,0),(195.0001,-120,-10,0,5,0),(195.5,-120,-10,0,5,0),(195.5001,120,-10,0,5,0),(196,0,-10,0,0,0),(206.3,0,90,0,0,0),(208.5,0,-10,0,0,0)],
    "21 碎裂撞擊": stepped_azimuth(
        [237.5,239.0,240.4,241.5,242.3,242.85,243.2,243.425,243.625],
        [-90,90,-90,90,-90,90,-90,90,-90]),
    "22 爆炸與醒來": [(254.8,0,0,0,0,0),(254.96,0,0,0,0,0),
                       (255.04,0,0,1,0,0),(255.1,0,0,0,0,90)],
    "23 驚醒_一震": [(289,0,0,1,0,0)],
    "24 切換視窗": [(292,45,0,0,0,0),(292.6,-45,0,0,0,0)],
    "25 遊戲_按鍵": [(292.8,0,0,0,0,0)],
    "26 遊戲_撿河燈": [(293.7,0,0,0,0,45),(300,0,0,0,0,45)],
    "27 遊戲_音樂": [(293.1,0,0,0,0,25),(300,0,0,0,0,25)],
}

PARAMS = [(-180, 180, 0), (-10, 90, 0), (0, 1, 0), (-60, 12, 0), (0, 180, 0)]


def guid() -> str:
    return "{" + str(uuid.uuid4()).upper() + "}"


def split_tracks(project: str) -> tuple[str, list[str]]:
    lines = project.splitlines()
    starts = [i for i, line in enumerate(lines) if line.startswith("  <TRACK ")]
    if not starts:
        raise ValueError("No top-level tracks found in source RPP")
    header = "\n".join(lines[:starts[0]])
    tracks = []
    for start in starts:
        depth = 0
        for i in range(start, len(lines)):
            stripped = lines[i].strip()
            if stripped.startswith("<"):
                depth += 1
            elif stripped == ">":
                depth -= 1
                if depth == 0:
                    tracks.append("\n".join(lines[start:i+1]))
                    break
        else:
            raise ValueError(f"Unclosed track starting at line {start+1}")
    return header, tracks


def track_name(block: str) -> str:
    m = re.search(r'^    NAME (?:"(.*)"|(.*))$', block, re.M)
    return (m.group(1) if m.group(1) is not None else m.group(2)) if m else ""


def norm(value: float, lo: float, hi: float) -> float:
    return min(1.0, max(0.0, (value - lo) / (hi - lo)))


def parm_envelope(index: int, points: list[tuple[float, float]], limits: tuple[float,float,float]) -> str:
    lo, hi, default = limits
    out = [f'<PARMENV {index} {lo:g} {hi:g} {default:g}', f'  EGUID {guid()}', '  ACT 1 -1', '  VIS 0 0 1', '  LANEHEIGHT 0 0', '  ARM 0', '  DEFSHAPE 0 -1 -1']
    for t, value in points:
        out.append(f'  PT {t:.6f} {norm(value,lo,hi):.9f} 0')
    out.append('>')
    return "\n".join(out)


def fx_chain(track: str) -> str:
    cue = CUES.get(track, [(0,0,0,0,0,0)])
    # The plugin state stores five initial slider values followed by 59 unused
    # parameter slots, as specified by REAPER's 64-value JSFX state chunk.
    values = [norm(v, *PARAMS[i][:2]) for i,v in enumerate(cue[0][1:])]
    state = " ".join(f"{x:.9f}" for x in values + [0.0] * 59)
    lines = ['    <FXCHAIN', '      SHOW 0', '      LASTSEL 0', '      DOCKED 0', '      BYPASS 0 0 0', '      <JS "ring_panner_16ch.jsfx" "ring_panner_16ch"', f'        {state}', '      >', '      FLOATPOS 0 0 0 0', f'      FXID {guid()}']
    for index, limits in enumerate(PARAMS):
        points = [(t, row[index+1]) for row in cue for t in [row[0]]]
        lines.extend("      " + x if not x.startswith('>') else '      >' for x in parm_envelope(index, points, limits).splitlines())
    lines.append('      WAK 0 0')
    lines.append('    >')
    return "\n".join(lines)


def edit_source_track(block: str, stem: str, close_depth: int) -> str:
    folder_field = 2 if close_depth < 0 else 0
    block = re.sub(r'^(    ISBUS )\d+ -?\d+\s*$', f'    ISBUS {folder_field} {close_depth}', block, count=1, flags=re.M)
    block = re.sub(r'^(    NCHAN )\d+\s*$', r'\g<1>16', block, count=1, flags=re.M)
    block = re.sub(r'^    HWOUT .*\n', '', block, flags=re.M)
    # Swap the empty source-track FXCHAIN with the JSFX + five cue envelopes.
    match = re.search(r'^    <FXCHAIN\n.*?^    >$', block, re.M | re.S)
    if match:
        block = block[:match.start()] + fx_chain(stem) + block[match.end():]
    else:
        item = re.search(r'^    <ITEM\n', block, re.M)
        if not item:
            raise ValueError(f"No item or FXCHAIN insertion point found for {stem}")
        block = block[:item.start()] + fx_chain(stem) + "\n" + block[item.start():]
    return block


def edit_aux_track(block: str, name: str, media: str, close_depth: int, iid: int) -> str:
    """Use a pre-baked 16ch route as a live source routed through its folder bus."""
    block = re.sub(r'^(    NAME |      NAME ).*$',
                   lambda m: m.group(1) + f'"{name}"', block, flags=re.M)
    folder_field = 2 if close_depth < 0 else 0
    block = re.sub(r'^(    ISBUS )\d+ -?\d+\s*$',
                   f'    ISBUS {folder_field} {close_depth}', block, count=1, flags=re.M)
    block = re.sub(r'^    MUTESOLO .*$', '    MUTESOLO 0 0 0', block, count=1, flags=re.M)
    block = re.sub(r'^    MAINSEND .*$', '    MAINSEND 1 0', block, count=1, flags=re.M)
    block = re.sub(r'^    HWOUT .*\n', '', block, flags=re.M)
    block = re.sub(r'^(\s+FILE )".*"$', rf'\g<1>"{media}"', block, count=1, flags=re.M)
    block = re.sub(r'^(      IID )\d+$', rf'\g<1>{iid}', block, count=1, flags=re.M)
    for old in set(re.findall(r'\{[0-9A-Fa-f-]{36}\}', block)):
        block = block.replace(old, guid())
    return block


def bus(name: str, depth: int, main: bool = False) -> str:
    ident = guid()
    hw = '    HWOUT 0 0 1 0 0 0 8192 -1:U -1\n' if main else ''
    mainsend = '0 0' if main else '1 0'
    return f'''  <TRACK {ident}
    NAME "{name}"
    PEAKCOL 32548991
    BEAT -1
    AUTOMODE 0
    VOLPAN 1 0 -1 -1 1
    MUTESOLO 0 0 0
    IPHASE 0
    PLAYOFFS 0 1
    ISBUS 1 {depth}
    BUSCOMP 0 0 0 0 0
    SHOWINMIX 1 0.6667 0.5 1 0.5 0 0 0 0
    LANEREC -1 -1 -1 0
    SEL 0
    REC 0 0 1 0 0 0 0 0
    TRACKHEIGHT 0 0 0 0 0 0 0
    INQ 0 0 0 0.5 100 0 0 100
    NCHAN 16
    FX 1
    TRACKID {ident}
    PERF 0
    MIDIOUT -1 -1
    MAINSEND {mainsend}
{hw}    <FXCHAIN
      SHOW 0
      LASTSEL 0
      DOCKED 0
    >
  >'''


def build(project: str) -> str:
    header, blocks = split_tracks(project)
    by_name = {track_name(b): b for b in blocks}
    expected = [stem for _, stems in GROUPS for stem in stems]
    if len(expected) != 27 or len(set(expected)) != 27:
        raise ValueError("Group specification must contain 27 unique stems")
    missing = [x for x in expected if x not in by_name]
    if missing:
        raise ValueError("Source project missing tracks: " + ", ".join(missing))
    for stem, points in CUES.items():
        times = [point[0] for point in points]
        if times != sorted(times) or len(times) != len(set(times)):
            raise ValueError(f"Cue times must be strictly increasing for {stem}")
        for point in points:
            for value, (lo, hi, _) in zip(point[1:], PARAMS):
                if not lo <= value <= hi:
                    raise ValueError(f"Out-of-range panner cue for {stem}: {point}")
    backups = [n for n in by_name if n.startswith("環繞主體 ") and ("DJ版" in n or "完整版" in n)]
    if len(backups) != 2:
        raise ValueError(f"Expected two pre-baked backup tracks, got {len(backups)}")
    aux_template = by_name[backups[0]]
    result = []
    if "畫面同步" in by_name:
        result.append(by_name["畫面同步"])
    result.append(bus("16ch 環繞主體 Bus", 1, True))
    for gi, (group, stems) in enumerate(GROUPS):
        result.append(bus(group, 1))
        for si, stem in enumerate(stems):
            closes = 0
            if si == len(stems)-1:
                closes = -2 if gi == len(GROUPS)-1 else (0 if gi == 5 else -1)
            result.append(edit_source_track(by_name[stem], stem, closes))
            if gi == 5 and si == len(stems)-1:
                for bi, (ball_name, media) in enumerate(BALL_TRACKS):
                    close = -1 if bi == len(BALL_TRACKS)-1 else 0
                    result.append(edit_aux_track(aux_template, ball_name, media, close, 4 + bi))
    for name in backups:
        block = by_name[name]
        block = re.sub(r'^    MUTESOLO .*$', '    MUTESOLO 1 0 0', block, count=1, flags=re.M)
        block = re.sub(r'^    ISBUS .*$', '    ISBUS 0 0', block, count=1, flags=re.M)
        result.append(block)
    return header + "\n" + "\n".join(result) + "\n>\n"


def main():
    if not JSFX.exists():
        raise SystemExit(f"Missing JSFX source: {JSFX}")
    project = SOURCE.read_text(encoding="utf-8-sig")
    # REAPER resolves JSFX by resource effect name. Stage a project-local copy
    # as well so this exact source can be installed into the user's Effects dir.
    OUTPUT.write_text(build(project), encoding="utf-8", newline="\n")
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
