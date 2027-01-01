const get=id=>document.getElementById(id);
const words=await (await fetch("./ui.json")).json();
const mode=(await (await fetch("./mode.txt")).text()).trim();
const index=["trail","race","studio"].indexOf(mode);
const profile=["outdoors","copilot","creator"][index];
const [language,course,a,b,format]=["lang","course","a","b","format"].map(get);
const studio=mode==="studio",trail=mode==="trail";
get("media").hidden=!studio;
get("sliders").hidden=studio;
get("more").hidden=studio;
get("save").hidden=!studio;
get("endpoint").textContent="https://gpx.toys/mcp/"+profile;
Object.assign(a,trail?{min:5,max:20,step:0.25,value:17}:{min:2,max:20,step:.5,value:5});
Object.assign(b,trail?{min:1,max:4,step:.25,value:2.5}:{min:20,max:240,step:5,value:90});
const lang=navigator.language.slice(0,2);
language.value=Object.hasOwn(words,lang)?lang:"en";
const time=x=>[Math.floor(x)%24,Math.round((x%1)*60)].map(n=>String(n).padStart(2,"0")).join(":");
const txt=(selector,text)=>document.querySelector(selector).textContent=text;
let last="";
function draw(){
  const l=language.value,t=words[l],alt=course.value==="detour",km=alt?5.76899:4.94897,up=alt?280:270;
  const n=(v,p=1)=>Number(v).toLocaleString(l,{maximumFractionDigits:p});
  const x=+a.value,y=+b.value;
  document.documentElement.lang=l;
  document.title="GPX Toys · "+t[mode];
  language.setAttribute("aria-label",t.language);
  txt("h1",t[mode]);
  txt("label[for=course]",t.fictional);
  txt("label[for=format]",t.format);
  txt("label[for=a]",trail?t.utc:t.speed);
  txt("label[for=b]",trail?t.duration:t.cutoff);
  txt("output[for=a]",trail?time(x):n(x));
  txt("output[for=b]",n(y,2));
  for (const o of [...format.options,...course.options]) o.textContent=t[o.value==="pass"?"original":o.value];
  const lines=[[t.course,"Paper Pass · "+n(km,2)+" km"],[t.ascent,up+" m"]];
  if(trail){
    const dark=Array.from({length:9},(_,i)=>x+y*i/8).filter(h=>h>19.21).length;
    const checkpoint=4;
    const arrival=x+y*checkpoint/8;
    lines.push([t.finish,time(x+y)],[t.dark,dark+" / 9"],[t.sample,"21.06.2025"],[t.time,"½ · "+time(arrival)+" UTC"],
      [t.temp,n((alt?6:9)-Math.abs(arrival-14)*.6)+" °C"],[t.wind,(alt?32:22)+" km/h"],
      [t.snow,alt?t.unknown:"25%"],[t.tests,alt?t.unknown:"3"]);
    txt("#help",t.fiction);
  } else if(!studio){
    const seconds=Math.round(km*3600/x)+up*6,delta=y*60-seconds;
    lines.push([t.change,(alt?"+":"−")+"820 m"],[t.estimate,n(seconds/60)+" min"],[t.margin,(delta>=0?"+":"")+n(delta/60)+" min"]);
    txt("#help",t.explain);
  }
  txt("#more summary",t.details);
  get("stats").replaceChildren(...lines.map(([label,value])=>{
    const row=document.createElement("div"),name=document.createElement("small");
    name.textContent=label;
    row.className="line";
    row.append(name,value);
    return row;
  }));
  const kind=studio?format.value:"map";
  const video=kind==="video",file=course.value+"-"+kind+(video?".mp4":".png");
  if(file!==last){
    const node=document.createElement(video?"video":"img");
    if(video){node.controls=true;node.playsInline=true;}
    node.src=file;
    get("preview").replaceChildren(node);
    last=file;
  }
  const media=get("preview").firstChild;
  media.alt=t[kind]+" · Paper Pass";
  media.setAttribute("aria-label",media.alt);
  get("save").href=file;
  get("save").textContent=t.download+" "+(video?"MP4":"PNG")+" ↓";
  get("sample").href=course.value+".gpx";
  get("open").href="https://gpx.toys"+t.links[index];
  get("open").textContent=t.open+" ↗";
}
for (const el of [a,b,course,format,language]) el.addEventListener("input",draw);
draw();
