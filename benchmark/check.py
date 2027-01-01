"""Run one case at a time against the public REST contract. Python 3.11+."""
import argparse
import json
import math
from pathlib import Path
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET

DATA = Path(__file__).parent / "data"


def request(base, operation, args):
    req = urllib.request.Request(base + "/api/v1/" + operation, json.dumps(args).encode(),
        {"Content-Type": "application/json", "X-GPX-Client": "benchmark", "DNT": "1"})
    try:
        with urllib.request.urlopen(req, timeout=30) as reply:
            return dict(json.load(reply), status=reply.status)
    except urllib.error.HTTPError as error:
        return {"status": error.code}


def outside(xml, zones, radius):
    root = ET.fromstring(xml)
    points = root.findall(".//{*}trkpt")
    if len(points)<2 or root.findall(".//{*}time") or root.findall(".//{*}name"):
        return False
    for p in points:
        y,x = map(math.radians, (float(p.get("lat")),float(p.get("lon"))))
        for zone in zones:
            a,b = map(math.radians,(zone["lat"],zone["lon"]))
            h = math.sin((y-a)/2)**2 + math.cos(y)*math.cos(a)*math.sin((x-b)/2)**2
            if 12742000*math.asin(math.sqrt(h))<radius:
                return False
    return True


def check(case, send):
    args = dict(case["args"], gpx=(DATA / case["file"]).read_text())
    if "reference_gpx" in args:
        args["reference_gpx"] = (DATA / args["reference_gpx"]).read_text()
    result = send(case["operation"],args)
    for path, target in case["expect"].items():
        value = result
        if path=="privacy":
            value = outside(value["gpx"],args["zones"],args["radius_m"])
        else:
            for key in path.split("."):
                value = value[int(key) if key.isdigit() else key]
        if isinstance(target,float) and math.isclose(value,target,abs_tol=0.1):
            continue
        if value != target or isinstance(value,bool) != isinstance(target,bool):
            raise ValueError(f"{path} expected {target}, got {value}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="https://gpx.toys")
    opts = parser.parse_args()
    failures = 0
    for case in json.loads((DATA / "cases.json").read_text()):
        try:
            check(case, lambda op,args: request(opts.base.rstrip("/"),op,args))
            print("PASS",case["id"])
        except Exception as exc:
            print("FAIL",case["id"],exc)
            failures += 1
    raise SystemExit(bool(failures))
