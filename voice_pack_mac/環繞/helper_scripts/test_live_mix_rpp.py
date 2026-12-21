#!/usr/bin/env python3
"""Automated structural tests for the generated LiveMix REAPER project."""
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent / "夢境_環繞_LiveMix.rpp"
sys.path.insert(0, str(HERE))
from build_live_mix_rpp import GROUPS, split_tracks, track_name


def main():
    text = PROJECT.read_text(encoding="utf-8")
    _, tracks = split_tracks(text)
    names = [track_name(t) for t in tracks]
    expected = [s for _, stems in GROUPS for s in stems]
    actual = [n for n in names if re.match(r"^\d\d ", n)]
    assert len(actual) == 27 and sorted(actual) == sorted(expected), (len(actual), actual)
    assert len(names) == 41, f"expected sync + main + 8 groups + 27 sources + 2 ball routes + 2 backups, got {len(names)}"
    assert names[0] == "畫面同步"
    assert names[1] == "16ch 環繞主體 Bus"
    assert [n for n in names if n.startswith("GRP ")] == [g for g, _ in GROUPS]
    balls = [n for n in names if n.startswith("球")]
    assert balls == ["球1 預設路線", "球2 預設路線"], balls

    depth = 0
    hardware = []
    owner_group = None
    expected_group = {stem: group for group, stems in GROUPS for stem in stems}
    for i, block in enumerate(tracks):
        if track_name(block).startswith("GRP "):
            owner_group = track_name(block)
        m = re.search(r"^    ISBUS (\d+) (-?\d+)$", block, re.M)
        assert m, f"track lacks folder state: {track_name(block)}"
        kind, delta = int(m.group(1)), int(m.group(2))
        if kind == 1:
            depth += delta
        elif kind == 2:
            depth += delta
        assert depth >= 0, f"folder underflow at {track_name(block)}"
        if "    HWOUT " in block:
            hardware.append(track_name(block))
        if track_name(block) in expected:
            assert owner_group == expected_group[track_name(block)], (track_name(block), owner_group)
            assert "    NCHAN 16\n" in block
            assert "    MAINSEND 1 0\n" in block
            assert block.count('<JS "ring_panner_16ch.jsfx" "ring_panner_16ch"') == 1
            assert len(re.findall(r"^      FXID \{[0-9A-F-]+\}$", block, re.M)) == 1
            assert len(re.findall(r"^      <PARMENV [0-4] ", block, re.M)) == 5
            assert len(re.findall(r'^        FILE "音軌/\d\d .*\.flac"$', block, re.M)) == 1
            envs = re.findall(r"^      <PARMENV [0-4] .*?\n(.*?)^      >$", block, re.M | re.S)
            assert len(envs) == 5
            for env in envs:
                times = [float(x) for x in re.findall(r"^\s+PT ([0-9.]+) ", env, re.M)]
                assert times and times == sorted(times) and len(times) == len(set(times)), track_name(block)
    assert depth == 0, f"folder depth not balanced: {depth}"
    assert hardware.count("16ch 環繞主體 Bus") == 1
    backups = [n for n in names if n.startswith("環繞主體 ")]
    assert len(backups) == 2 and set(hardware) == {"16ch 環繞主體 Bus", *backups}, hardware
    main = tracks[names.index("16ch 環繞主體 Bus")]
    assert "    NCHAN 16\n" in main and "    MAINSEND 0 0\n" in main
    for backup in backups:
        block = tracks[names.index(backup)]
        assert re.search(r"^    MUTESOLO 1 0 0$", block, re.M), f"backup not muted: {backup}"
        assert "    NCHAN 16\n" in block
    for ball in balls:
        block = tracks[names.index(ball)]
        assert "    NCHAN 16\n" in block
        assert "    MAINSEND 1 0\n" in block
        assert "    HWOUT " not in block
        assert re.search(r'^        FILE "環繞/' + re.escape(ball[:2]) + r'_預設路線_16ch\.wav"$', block, re.M)
    assert not re.search(r"JYPad|手畫球|球1 沒人動|球2 沒人動|HWOUT (?:16|17|18|34)\b", text, re.I)
    print("PASS: 27 unique stems, 8 groups, balanced folder routing, 27 panners × 5 envelopes, HWOUT and muted backups")


if __name__ == "__main__":
    main()
