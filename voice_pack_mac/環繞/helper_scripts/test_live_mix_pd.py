#!/usr/bin/env python3
"""Structural checks for the generated Pure Data LiveMix patch."""
from pathlib import Path
import re

PATCH = Path(__file__).resolve().parent.parent / "環繞_64聲道_LiveMix.pd"


def main():
    text = PATCH.read_text(encoding="utf-8")
    objects = [line for line in text.splitlines() if line.startswith("#X ") and not line.startswith("#X connect ") and not line.startswith("#X coords")]
    adc = [line for line in objects if re.search(r"\badc~", line)]
    assert len(adc) == 1 and re.search(r"adc~ 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16;", adc[0]), adc
    assert not re.search(r"adc~\s+(?:1[7-9]|[2-5]\d)\b", text)
    assert not re.search(r"JYPAD|netreceive\s+4002|\btake[12]\b", text, re.I), "DJ/JYPAD object remains"
    assert "球1預設路線" not in text and "球2預設路線" not in text, "stale DJ route label remains"
    assert any("dac~ 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 43 44 45 46 47 48 49 50 51 52 53 54 55 56 57 58 59 60 61 62 63 64;" in line for line in objects)
    for line in text.splitlines():
        if line.startswith("#X connect "):
            assert line.count(";") == 1, line
            fields = line.rstrip(";").split()
            src, dst = int(fields[2]), int(fields[4])
            assert src < len(objects) and dst < len(objects), line
    print(f"PASS: one 16ch ADC, 64ch DAC, {len(objects)} objects and valid connection indices")


if __name__ == "__main__":
    main()
