"""Three small public API clients. Only the two bundled fictional routes can be sent."""
import base64
import datetime as dt
import json
import os
from pathlib import Path
import tempfile
import urllib.request

import gradio as gr

ROOT = Path(__file__).resolve().parent
DATA = ROOT if (ROOT / "pass.gpx").exists() else ROOT.parent / "benchmark" / "data"
TRACKS = {k:(DATA / f"{k}.gpx").read_text() for k in ("pass","detour")}
LANG = json.loads((ROOT / "labels.json").read_text(encoding="utf-8"))
NAMES = {"trail":"GPX Trail Intelligence","studio":"GPX Activity Studio","race":"GPX Race Intelligence"}
KIND = (ROOT / "mode.txt").read_text().strip() if (ROOT / "mode.txt").exists() else os.getenv("GPX_DEMO","trail")
FILES = tempfile.TemporaryDirectory()
BASE = "https://gpx.toys/api/v1/"


def api(kind,op,course,**options):
    body = json.dumps(dict(gpx=TRACKS[course],**options)).encode()
    req = urllib.request.Request(BASE+op,body,{"Content-Type":"application/json","X-GPX-Client":"space-"+kind})
    with urllib.request.urlopen(req,timeout=55) as response:
        return json.load(response)


def gpx_trail(language:str, course:str, delay:int, hours:float, external:bool=False):
    """Estimate daylight on a fictional mountain track. Only request live data with explicit consent.

    Args:
        language: en, ro, de, fr, es or it.
        course: pass or detour. No file uploads.
        delay: Hours from the next full UTC hour, 0 to 48.
        hours: Duration from 1 to 12 hours.
        external: Ask first. True shares the sample area with MET Norway, NASA and RTR.
    """
    t=LANG[language]
    if not (0<=delay<=48 and 1<=hours<=12):
        raise gr.Error(t["retry"])
    when=dt.datetime.now(dt.timezone.utc).replace(minute=0,second=0,microsecond=0)+dt.timedelta(hours=1+int(delay))
    args=dict(start_time=when.isoformat(),duration_hours=hours)
    try:
        day=api("trail","daylight",course,**args)["report"]["departures"][0]
    except (OSError,ValueError,KeyError):
        raise gr.Error(t["retry"]) from None
    lines=[f'**{t["finish"]}** · {day["finish"]}',f'{t["dark"]} · {day["dark_checkpoints"]} / {len(day["checkpoints"])}']
    report={"fictional":True,"daylight":day}
    if external is True:
        for op,field in [("route_conditions","temp"),("snow_cover","snow"),("mobile_coverage","tests")]:
            try:
                opts=args if op=="route_conditions" else ({"include_predictions":False} if op=="mobile_coverage" else {})
                r=api("trail",op,course,allow_external=True,**opts)["report"]
                report[op]=r
                if op=="route_conditions":
                    plan=r["departures"][0]
                    low,high,wind=(plan.get(k) for k in ("min_temperature_c","max_temperature_c","max_wind_kmh"))
                    if low is not None and high is not None:
                        lines.append(f'{t["temp"]} · {low} – {high} °C')
                    else:
                        lines.append(t["temp"]+" · "+t["unknown"])
                    if wind is not None:
                        lines.append(f'{t["wind"]} · {wind} km/h')
                elif op=="snow_cover":
                    s=r["estimated_sampled_distance_pct"]
                    missing=s["cloud"]+s["unknown"]
                    seen=t["unknown"] if missing>=100 else f'{s["snow"]:.1f}%'
                    lines.append(f'{t["snow"]} · {seen}  \n{t["missing"]} · {missing:.1f}%')
                else:
                    lines.append(t["tests"]+" · "+(str(r["tests"]) if r["tests"] else t["unknown"]))
            except (OSError,ValueError,KeyError,IndexError):
                report[op]=None
                lines.append(t[field]+" · "+t["unknown"])
        lines.append("[MET Norway](https://api.met.no/) · NASA GIBS · [RTR-NetTest](https://www.netztest.at/en/interface) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)")
    return "\n\n".join(lines),report


def gpx_race(language:str, course:str, speed:float, cutoff:int):
    """Compare two fictional courses and estimate finish margin including ten minutes per 100 m ascent.

    Args:
        language: en, ro, de, fr, es or it.
        course: pass or detour.
        speed: Level pace in km/h between 2 and 20.
        cutoff: Time limit in minutes between 20 and 240.
    """
    t=LANG[language]
    if not (2<=speed<=20 and 20<=cutoff<=240):
        raise gr.Error(t["retry"])
    other="pass" if course=="detour" else "detour"
    try:
        comparison=api("race","compare",course,reference_gpx=TRACKS[other])["report"]
        pace=api("race","pace",course,speed_kmh=speed,minutes_per_100m=10)["report"]
    except (OSError,KeyError,ValueError):
        raise gr.Error(t["retry"]) from None
    seconds=pace["estimated_s"]
    delta=comparison["difference"]["distance_m"]
    margin=int(cutoff)*60-seconds
    return (f'**{t["estimate"]}** · {seconds//60}:{seconds%60:02d} min\n\n'
            f'{t["margin"]} · {margin/60:+.1f} min\n\n'
            f'{t["change"]} · {delta:+.0f} m · {t[other if other=="detour" else "original"]}',
            dict(fictional=True,margin_s=margin,comparison=comparison,pace=pace))


def gpx_studio(language:str, course:str, output:str):
    """Render a PNG poster, PNG map or short silent MP4 of the selected fictional course.

    Args:
        language: en, ro, de, fr, es or it.
        course: pass or detour.
        output: poster, map or video.
    """
    t=LANG[language]
    opts={"map":{},"poster":{"language":language,"theme":"dark"},
          "video":{"language":language,"seconds":3,"orientation":"portrait"}}[output]
    try:
        result=api("studio",output,course,**opts)["file"]
        data=base64.b64decode(result["base64"],validate=True)
        video=output=="video"
        if not (data[4:8]==b"ftyp" if video else data.startswith(b"\x89PNG")):
            raise ValueError()
        suffix="mp4" if video else "png"
        dest=Path(FILES.name)/f"{course}-{output}-{language}.{suffix}"
        with tempfile.NamedTemporaryFile(dir=FILES.name,delete=False) as tmp:
            tmp.write(data)
        os.replace(tmp.name,dest)
        return str(dest), (None if video else str(dest))
    except (OSError,KeyError,ValueError):
        raise gr.Error(t["retry"]) from None


def build(kind):
    t=LANG["en"]
    with gr.Blocks(title=NAMES[kind],analytics_enabled=False,delete_cache=(3600,3600)) as app:
        lang=gr.Radio([("English","en"),("Română","ro"),("Deutsch","de"),("Español","es"),("Français","fr"),("Italiano","it")],
                      value="en",show_label=False)
        heading=gr.Markdown("# "+t[kind])
        def paths(s):
            return [(s["original"],"pass"),(s["detour"],"detour")]
        course=gr.Radio(paths(t),value="pass",label=t["fictional"])
        fields=[]
        if kind=="trail":
            with gr.Row():
                delay=gr.Slider(0,48,value=0,step=1,label=t["start"])
                hours=gr.Slider(1,12,value=2,step=.5,label=t["duration"])
            fields=[delay,hours,gr.Checkbox(False,label=t["allow"])]
        elif kind=="race":
            with gr.Row():
                fields=[gr.Slider(2,20,value=5,step=.5,label=t["speed"]),
                        gr.Slider(20,240,value=90,step=5,label=t["cutoff"])]
        else:
            fields=[gr.Radio([(t[x],x) for x in ("poster","map","video")],value="poster",label=t["format"])]
        run=gr.Button(t["run"],variant="primary")
        if kind=="studio":
            image=gr.Image(label=None,show_label=False,interactive=False,format="png",height=360)
            outputs=[gr.File(label=t["download"],interactive=False),image]
        else:
            summary=gr.Markdown()
            with gr.Accordion(t["details"],open=False) as details:
                note=gr.Markdown(t["note"])
                raw=gr.JSON(show_label=False)
            outputs=[summary,raw]
        def translate(language):
            s=LANG[language]
            updates=[gr.update(value="# "+s[kind]),gr.update(choices=paths(s),label=s["fictional"]),gr.update(value=s["run"])]
            if kind=="studio":
                return updates+[gr.update(label=s["format"],choices=[(s[x],x) for x in ("poster","map","video")]),gr.update(label=s["download"],value=None),None]
            labels=["speed","cutoff"] if kind=="race" else ["start","duration","allow"]
            return updates+[gr.update(label=s[x]) for x in labels]+[gr.update(label=s["details"]),s["note"],None,None]
        lang.change(translate,[lang],[heading,course,run,*fields,*([] if kind=="studio" else [details,note]),*outputs],api_visibility="private")
        gr.on(triggers=[control.input for control in [course,*fields]],fn=lambda:(None,None),
              outputs=outputs,api_visibility="private",queue=False)
        run.click({"trail":gpx_trail,"studio":gpx_studio,"race":gpx_race}[kind],[lang,course,*fields],outputs,api_name="gpx_"+kind,concurrency_limit=1)
    return app


if __name__=="__main__":
    build(KIND).queue(max_size=8).launch(mcp_server=True,show_error=False)
