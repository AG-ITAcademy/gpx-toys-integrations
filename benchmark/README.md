# Paper Pass GPX benchmark

Run `python benchmark/check.py` from the repository root with Python 3.11+. The runner sends 13 fictional cases to the public GPX Toys REST service, with analytics disabled. The two provider tests require rejection before any external request. To test another implementation, pass --base followed by a compatible server origin. No keys or paid model calls are needed.

The base track measures 4,948.97 m with 270 m ascent. The detour adds 820.02 m. At 5 km/h plus ten minutes per 100 m climbed, the base finish is 5,183 seconds. The gap discards a connecting edge. An elevation spike inflates raw ascent to 6,760 m. An implausible location jump is a review signal and cannot establish fraud. The privacy test checks every remaining point against two circles and checks for timestamps and names. The GeoJSON test checks longitude first.

Daylight uses fixed UTC dates. No live weather, snow or reception reading is a stable ground truth. These files are synthetic and unsuitable for navigation. Point distances allow 0.1 m rounding. Count one point for each complete case. Report failed and unavailable tests explicitly.

The [fixture data](data) is CC0 1.0. The Python runner is MIT.
