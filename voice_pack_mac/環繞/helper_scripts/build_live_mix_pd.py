#!/usr/bin/env python3
"""Create the no-DJ Pure Data 16ch-to-64ch patch beside the source patch."""
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent.parent
SOURCE = HERE / "環繞_64聲道_簡化.pd"
OUTPUT = HERE / "環繞_64聲道_LiveMix.pd"


def build(source: str) -> str:
    lines = source.splitlines()
    objects = []
    other = []
    for line in lines:
        if line.startswith("#X connect "):
            continue
        if line.startswith("#X ") and not line.startswith("#X coords"):
            objects.append(line)
        else:
            other.append(line)
    # Original object indices 3,4,6,7,8,9 are DJ inputs and their sum chain.
    removed = {3, 4, 6, 7, 8, 9}
    kept = [(old, line) for old, line in enumerate(objects) if old not in removed]
    remap = {old: new for new, (old, _) in enumerate(kept)}
    rewritten = []
    for old, line in kept:
        if old == 0:
            line = "#X text 20 10 環繞 64 聲道 LiveMix：Reaper 輸入 1-16 主體;"
        elif old == 2:
            line = "#X obj 20 88 adc~ 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16;"
        elif old == 5:
            line = "#X obj 20 128 snake~ in 16;"
        elif "球1預設路線" in line and "球2預設路線" in line:
            line = "#X text 105 63 主體（BlackHole 輸入 1-16）;"
        rewritten.append(line)
    # Keep valid source-to-encoder flow, then all original decoder/control wires.
    wires = []
    for channel in range(16):
        wires.append(f"#X connect {remap[2]} {channel} {remap[5]} {channel};")
    wires.append(f"#X connect {remap[5]} 0 {remap[10]} 0;")
    original_wires = [line for line in source.splitlines() if line.startswith("#X connect ")]
    for line in original_wires:
        _, _, a, ao, b, bi = line.rstrip(";").split()
        a, b = int(a), int(b)
        if a in removed or b in removed or a in (2, 5) or b in (2, 5, 8, 9):
            continue
        wires.append(f"#X connect {remap[a]} {ao} {remap[b]} {bi};")
    # Keep canvas metadata first, then objects and their connections.
    header = [line for line in other if line.startswith("#N ")]
    tail = [line for line in other if not line.startswith("#N ")]
    return "\n".join(header + rewritten + wires + tail) + "\n"


def main():
    source = SOURCE.read_text(encoding="utf-8")
    output = build(source)
    OUTPUT.write_text(output, encoding="utf-8", newline="\n")
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
