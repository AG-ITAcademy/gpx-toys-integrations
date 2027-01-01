import { SaxesParser } from "saxes";
import { operations, type API } from "./operations.js";
export { operations, type API };
export type Operation = keyof API;
export type Input<K extends Operation> = API[K]["input"];
export type Output<K extends Operation> = API[K]["output"];
export type Point = {lat:number; lon:number; elevation?:number; time?:string};
export type Track = {segments:Point[][]; waypoints:Point[]; distanceM:number; points:number};
const limit = 1048576;
const bytes = (s:string) => new TextEncoder().encode(s).length;
export class GpxError extends Error {
  constructor(public readonly code:"input"|"limit"|"response"|"network"|"cancelled"|"permission",
              message:string,public readonly status=0, public readonly retryAfter?:string) {
    super(message); this.name="GpxError";
  }
}
function invalid():never {throw new GpxError("input","Expected a GPX track, route or waypoints with valid coordinates.");}
function number(s:string, min=-Infinity,max=Infinity) {
  if (!s || !/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$/.test(s.trim())) invalid();
  const v=Number(s);
  if (!Number.isFinite(v) || v<min || v>max) invalid();
  return v;
}
function distance(a:Point,b:Point) {
  const rad=Math.PI/180;
  const h=Math.sin((a.lat-b.lat)*rad/2)**2 + Math.cos(a.lat*rad)*Math.cos(b.lat*rad)*Math.sin((a.lon-b.lon)*rad/2)**2;
  return 12742000*Math.asin(Math.sqrt(Math.min(1,h)));
}
/** Local, bounded structural validation. This is not a full GPX XSD validator. */
export function parseGpx(xml:string):Track {
  if(typeof xml!=="string") invalid();
  if(xml.length>limit || bytes(xml)>limit) throw new GpxError("limit","GPX exceeds 1 MiB.");
  const parser=new SaxesParser({xmlns:true});
  const stack:string[]=[], segments:Point[][]=[], waypoints:Point[]=[];
  let point:Point|undefined, value="", ns="", distanceM=0, points=0;
  parser.on("doctype",invalid);
  parser.on("opentag",tag=>{
    if(stack.length>=64) invalid();
    if(!stack.length){
      ns=tag.uri;
      if(tag.local!=="gpx" || (ns && !/^http:\/\/www\.topografix\.com\/GPX\/1\/[01]$/.test(ns))) invalid();
    }
    stack.push(tag.uri===ns?tag.local:"_");
    const path=stack.join("/");
    if(path==="gpx/trk/trkseg" || path==="gpx/rte") segments.push([]);
    if(["gpx/trk/trkseg/trkpt","gpx/rte/rtept","gpx/wpt"].includes(path)) {
      point={lat:number(tag.attributes.lat?.value,-90,90),lon:number(tag.attributes.lon?.value,-180,180)};
      if(tag.local==="wpt") waypoints.push(point);
      else {
        const part=segments[segments.length-1];
        if(part.length) distanceM+=distance(part[part.length-1],point);
        part.push(point); points++;
      }
    }
    value="";
  });
  const append=(s:string)=>{if(point) value+=s};
  parser.on("text",append); parser.on("cdata",append);
  parser.on("closetag",()=>{
    if(point && /^(gpx\/trk\/trkseg\/trkpt|gpx\/rte\/rtept|gpx\/wpt)(\/(ele|time))?$/.test(stack.join("/"))){
      const key=stack.at(-1);
      if(key==="ele") point.elevation=number(value);
      else if(key==="time") {
        if(!Number.isFinite(Date.parse(value.trim()))) invalid();
        point.time=value.trim();
      } else point=undefined;
    }
    stack.pop();
  });
  try { parser.write(xml).close(); } catch {invalid();}
  if(!points && !waypoints.length) invalid();
  return {segments:segments.filter(x=>x.length),waypoints,distanceM,points};
}
export async function readGpx(file:Blob) {
  if(file.size>limit) throw new GpxError("limit","GPX exceeds 1 MiB.");
  let xml:string;
  try {xml=new TextDecoder("utf-8",{fatal:true}).decode(await file.arrayBuffer());} catch {invalid();}
  return {xml,track:parseGpx(xml)};
}
export type Consent = {allowUpload:true; signal?:AbortSignal};
export function createClient(options:{fetch?:typeof fetch; baseURL?:string}={}) {
  const root=new URL(options.baseURL ?? "https://gpx.toys");
  if(root.username || root.password || root.search || root.hash ||
     (root.protocol!=="https:" && !(root.protocol==="http:" && ["localhost","127.0.0.1","[::1]"].includes(root.hostname)))) invalid();
  return async function call<K extends Operation>(op:K,input:Input<K>,consent:Consent):Promise<Output<K>> {
    if(consent?.allowUpload!==true) throw new GpxError("permission","Confirm sending the input before calling the API.");
    if(!operations.includes(op)) invalid();
    const body=JSON.stringify(input);
    if(bytes(body)>limit) throw new GpxError("limit","JSON request exceeds 1 MiB.");
    let res:Response;
    try {
      res=await (options.fetch ?? fetch)(root.href.replace(/\/$/,"")+"/api/v1/"+op,{
        method:"POST",body,credentials:"omit",redirect:"error",referrerPolicy:"no-referrer",
        headers:{"Content-Type":"application/json","X-GPX-Client":"typescript"},signal:consent.signal});
    } catch {
      if(consent.signal?.aborted) throw new GpxError("cancelled","Request cancelled.");
      throw new GpxError("network","Could not contact the API.");
    }
    if(!res.ok) throw new GpxError(res.status===413||res.status===429?"limit":"response","API request failed ("+res.status+").",res.status,res.headers.get("retry-after")??undefined);
    const reader=res.body?.getReader();
    if(!reader) throw new GpxError("response","Missing response.");
    let size=0,text="";
    const decoder=new TextDecoder("utf-8",{fatal:true});
    try {
      while(true) {
        const {done,value}=await reader.read();
        if(done) break;
        if((size+=value.length)>4*limit){await reader.cancel();throw new GpxError("limit","Result exceeds 4 MiB.");}
        text+=decoder.decode(value,{stream:true});
      }
      const result=JSON.parse(text+decoder.decode());
      if(typeof result?.source?.service!=="string") throw Error();
      return result;
    } catch(e) {
      if(e instanceof GpxError) throw e;
      throw new GpxError("response","Unreadable GPX Toys result.");
    }
  };
}
export const call=createClient();
export function download(result:{file?:Output<"poster">["file"]; gpx?:string; text?:string; geojson?:unknown; format?:string}) {
  const {file,gpx,text,geojson,format}=result;
  if(file) {
    if(!/^[a-z0-9][a-z0-9._-]{0,127}$/i.test(file.name) || file.base64.length>4*limit) invalid();
    try {return {name:file.name,blob:new Blob([Uint8Array.from(atob(file.base64),c=>c.charCodeAt(0))],{type:file.media_type})};}
    catch {invalid();}
  }
  if(gpx) return {name:"route.gpx",blob:new Blob([gpx],{type:"application/gpx+xml"})};
  if(geojson) return {name:"route.geojson",blob:new Blob([JSON.stringify(geojson)],{type:"application/geo+json"})};
  if(text && format && /^[a-z0-9]+$/i.test(format)) return {name:"route."+format,blob:new Blob([text],{type:"text/plain"})};
  throw new GpxError("response","No downloadable file in result.");
}
