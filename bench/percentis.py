#!/usr/bin/env python3
"""Calcula média, p50, p95, p99 e máximo da coluna de latência dos logs pgbench."""
import glob
import statistics as st
import sys

lat = []
for pattern in sys.argv[1:]:
    for filename in glob.glob(pattern):
        with open(filename, encoding="utf-8") as stream:
            for line in stream:
                cols = line.split()
                if len(cols) >= 3 and cols[2].isdigit():
                    lat.append(int(cols[2]) / 1000.0)
if not lat:
    sys.exit("nenhuma latência lida")
lat.sort()
def pct(p):
    return lat[min(len(lat) - 1, max(0, round(p / 100 * len(lat)) - 1))]
print(f"n={len(lat)} media={st.fmean(lat):.3f} p50={pct(50):.3f} p95={pct(95):.3f} p99={pct(99):.3f} max={lat[-1]:.3f} (ms)")
