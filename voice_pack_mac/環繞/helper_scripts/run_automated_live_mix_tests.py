#!/usr/bin/env python3
"""Rebuild and run the three automated LiveMix structural/numeric checks."""
from build_live_mix_rpp import SOURCE, OUTPUT, build
from build_live_mix_pd import SOURCE as PD_SOURCE, OUTPUT as PD_OUTPUT, build as build_pd
import test_ring_panner
import test_live_mix_rpp
import test_live_mix_pd


def main():
    OUTPUT.write_text(build(SOURCE.read_text(encoding="utf-8-sig")), encoding="utf-8", newline="\n")
    PD_OUTPUT.write_text(build_pd(PD_SOURCE.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    test_ring_panner.main()
    test_live_mix_rpp.main()
    test_live_mix_pd.main()
    print("PASS: all automated LiveMix checks completed")


if __name__ == "__main__":
    main()
