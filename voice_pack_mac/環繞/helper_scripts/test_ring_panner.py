#!/usr/bin/env python3
"""Automated reference checks for ring_panner_16ch.jsfx.

The JSFX uses the same ring interpolation as fix_spatial_motion.weights().
This checks all cue-sheet anchors, representative interpolated coordinates,
energy normalization, and that the JSFX declares the matching controls/pins.
"""
import importlib.util
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
JSFX = HERE.parent / "jsfx" / "ring_panner_16ch.jsfx"
spec = importlib.util.spec_from_file_location("spatial", HERE / "fix_spatial_motion.py")
spatial = importlib.util.module_from_spec(spec)
spec.loader.exec_module(spatial)


def spread(weights, amount):
    return [math.sqrt((1 - amount) * w * w + amount / 16) for w in weights]


def jsfx_model(az, el, diffuse):
    """Independent Python transcription of the JSFX per-channel equations."""
    if el <= -10:
        lo = hi = 0; frac = 0
    elif el < 0:
        lo, hi, frac = 0, 1, (el + 10) / 10
    elif el < 40:
        lo, hi, frac = 1, 2, el / 40
    elif el < 90:
        lo, hi, frac = 2, 3, (el - 40) / 50
    else:
        lo = hi = 3; frac = 0

    def ring_value(azimuth, ring_id, ch):
        azimuth = (azimuth % 360 + 360) % 360
        if ring_id == 0:
            step = 120; seg = math.floor(azimuth / step) % 3
            i0, i1 = 13 + seg, 13 + ((seg + 1) % 3)
        elif ring_id == 1:
            step = 45; seg = math.floor(azimuth / step) % 8
            i0, i1 = seg, (seg + 1) % 8
        elif ring_id == 2:
            step = 90; seg = math.floor(azimuth / step) % 4
            i0, i1 = 8 + seg, 8 + ((seg + 1) % 4)
        else:
            return 1.0 if ch == 12 else 0.0
        frac_az = (azimuth - seg * step) / step
        return math.cos(frac_az * math.pi / 2) if ch == i0 else math.sin(frac_az * math.pi / 2) if ch == i1 else 0.0

    out = []
    for ch in range(16):
        a = ring_value(az, lo, ch) * math.cos(frac * math.pi / 2)
        b = ring_value(az, hi, ch) * math.sin(frac * math.pi / 2)
        w = math.sqrt(a*a + b*b)
        out.append(math.sqrt((1-diffuse)*w*w + diffuse/16))
    return out


def main():
    source = JSFX.read_text(encoding="utf-8")
    for required in (
        "slider1:", "slider2:", "slider3:", "slider4:", "slider5:", "@sample", "out_pin:16",
        "function ring_value", "step=120;seg=floor(az/step)%3;i0=13+seg",
        "step=45;seg=floor(az/step)%8;i0=seg", "step=90;seg=floor(az/step)%4;i0=8+seg",
        "ring_id==3 ? (ch==12 ? 1 : 0)", "ch==i0 ? cos(frac*pi/2)",
        "a=ring_value(az_s-sw_s,ringLo,i)*cos(ringFrac*pi/2)",
        "az_delta>180 ? az_delta-=360 : az_delta < -180 ? az_delta+=360",
        "sp_s/16", "gain=10^(gn_s/20)",
    ):
        assert required in source, f"JSFX is missing {required}"
    anchors = [(0, 0), (45, 0), (90, 0), (180, 0), (-135, 0), (120, -10), (0, 40), (0, 90)]
    samples = anchors + [(-72.5, -4.25), (22.5, 20), (179.9, 65), (300, 89.99)]
    for az, el in samples:
        w = spatial.weights(az, el)
        actual = jsfx_model(az, el, 0)
        assert len(w) == 16
        assert max(abs(a-b) for a,b in zip(actual,w)) < 1e-12, (az, el, actual, w)
        assert abs(sum(x * x for x in w) - 1) < 1e-12, (az, el, sum(x*x for x in w))
        for amount in (0, 0.25, 0.5, 1):
            ws = spread(w, amount)
            model = jsfx_model(az, el, amount)
            assert max(abs(a-b) for a,b in zip(model,ws)) < 1e-12, (az, el, amount)
            assert abs(sum(x * x for x in ws) - 1) < 1e-12
    # Exact anchors must select the corresponding virtual speaker.
    for az, el, channel in [(0, 0, 0), (90, 0, 2), (180, 0, 4), (-135, 0, 5), (120, -10, 14), (0, 40, 8), (0, 90, 12)]:
        w = spatial.weights(az, el)
        assert w[channel] > 0.999999, (az, el, channel, w[channel])
    print(f"PASS: {len(samples)} coordinates, 4 spread settings, 7 exact anchors")


if __name__ == "__main__":
    main()
