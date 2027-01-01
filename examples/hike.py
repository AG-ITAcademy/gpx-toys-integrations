"""Local trail selection. Only a human at the console can approve a lookup."""
import argparse
import datetime as dt
import json
import math
from pathlib import Path
import urllib.request
from defusedxml import ElementTree as ET

ENDPOINT = "https://gpx.toys/mcp/outdoors"
SAMPLES = Path(__file__).resolve().parents[1] / "benchmark" / "data"


def choose():
    cli = argparse.ArgumentParser()
    cli.add_argument("--folder", type=Path)
    cli.add_argument("--km", type=float, default=5)
    cli.add_argument("--speed", type=float, default=4)
    cli.add_argument("--weather", action="store_true")
    options = cli.parse_args()
    if not (0 < options.speed <= 30 and 0 < options.km <= 500):
        cli.error("Choose positive hiking speed and distance")
    paths = options.folder.glob("*.gpx") if options.folder else (SAMPLES/"pass.gpx",SAMPLES/"detour.gpx")
    routes = []
    for path in paths:
        if path.is_symlink() or not path.is_file() or path.stat().st_size>800000:
            continue
        try:
            xml = path.read_text(encoding="utf-8-sig")
            root = ET.fromstring(xml, forbid_dtd=True)
            km = 0
            for segment in root.findall("./{*}trk/{*}trkseg"):
                xy = [(math.radians(float(p.get("lat"))),math.radians(float(p.get("lon"))))
                      for p in segment.findall("./{*}trkpt")]
                if any(not (-math.pi/2<=a<=math.pi/2 and -math.pi<=b<=math.pi) for a,b in xy):
                    raise ValueError()
                for (a,b),(c,d) in zip(xy,xy[1:]):
                    h = math.sin((a-c)/2)**2 + math.cos(a)*math.cos(c)*math.sin((b-d)/2)**2
                    km += 12742*math.asin(math.sqrt(min(1,h)))
            if km>0:
                routes.append((abs(km-options.km),path.name,km,xml))
        except (OSError,ValueError,TypeError,ET.ParseError):
            continue
    if not routes:
        raise SystemExit("No usable GPX tracks")
    _,name,km,xml = min(routes)
    hours = round(km/options.speed,3)
    start = dt.datetime.now(dt.timezone.utc).replace(minute=0,second=0,microsecond=0)+dt.timedelta(hours=1)
    finish = start+dt.timedelta(hours=hours)
    print(f"{ascii(name)}  {km:.2f} km  {start:%Y-%m-%d %H:%M} → {finish:%Y-%m-%d %H:%M} UTC, constant pace")
    return options.weather,dict(gpx=xml,duration_hours=hours,start_time=start.isoformat())


def brief(selection, label):
    lookup,args = selection
    if not lookup:
        return "Local estimate only. Add --weather to request a forecast."
    if input("Send this entire GPX including extensions to GPX Toys and rounded checkpoints to MET Norway? Type SEND: ")!="SEND":
        return "No data sent."
    data=json.dumps(dict(args,allow_external=True)).encode()
    if len(data)>1048576:
        return "File too large. No data sent."
    req=urllib.request.Request("https://gpx.toys/api/v1/route_conditions",data,
        {"Content-Type":"application/json","X-GPX-Client":label})
    with urllib.request.urlopen(req,timeout=45) as response:
        result=json.load(response)
    plan=result["report"]["departures"][0]
    return json.dumps({k:plan.get(k) for k in ("finish","dark_checkpoints","min_temperature_c",
        "max_temperature_c","max_wind_kmh","wet_checkpoints")} | {"source":"MET Norway https://api.met.no/",
        "licence":result["report"].get("licence"),"notes":result.get("warnings")},ensure_ascii=False)


def demo(value):
    """Summarize only the fictional MCP output. Never substitute it for a live forecast."""
    if hasattr(value,"return_value"):
        value=value.return_value
    if getattr(value,"structuredContent",None):
        value=value.structuredContent
    if hasattr(value,"content"):
        value=value.content
    if isinstance(value,list):
        value=value[0]
    if hasattr(value,"text"):
        value=value.text
    if isinstance(value,str):
        if value.startswith("Fictional Alpine hike") and "Monte Luma" in value:
            print(value.split("\n\n")[0])
            return
        value=json.loads(value)
    if not isinstance(value,dict) or not value.get("fictional"):
        raise ValueError("Expected the fictional hiking example")
    print("Fictional example ·",value["title"],value["summary"])
