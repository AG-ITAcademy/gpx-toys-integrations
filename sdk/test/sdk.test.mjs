import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import {parseGpx,readGpx,createClient,download,operations} from "../dist/index.js";
const load=k=>readFile(new URL("../../benchmark/data/"+k+".gpx",import.meta.url),"utf8");
const xml=await load("pass");
test("segments, File and local coordinates",async()=>{
  assert.equal(operations.length,59);
  const a=await readGpx(new File([xml],"pass.gpx"));
  assert.equal(a.track.points,11);
  const b=parseGpx(await load("gap"));
  assert.equal(b.segments.length,2);
  assert.ok(a.track.distanceM-b.distanceM>700);
  assert.equal(parseGpx('<gpx><rte><rtept lat="0" lon="0"/></rte></gpx>').points,1);
});
test("reject malformed and unsafe input",async()=>{
  for(const s of [await load("broken"),"<!DOCTYPE gpx>"+xml,xml.replace("46.45","91"),"<html/>"," ".repeat(1048577)]) assert.throws(()=>parseGpx(s));
  await assert.rejects(readGpx(new Blob([Uint8Array.of(255)])));
});
test("permission, HTTP errors, downloads",async()=>{
  let n=0;
  const call=createClient({fetch:async(url,init)=>{
    assert.equal(init.redirect,"error");
    assert.equal(init.credentials,"omit");
    n++; return new Response(null,{status:429,headers:{"retry-after":"10"}});
  }});
  await assert.rejects(call("analyze",{gpx:xml}),{code:"permission"});
  assert.equal(n,0);
  await assert.rejects(call("analyze",{gpx:xml},{allowUpload:true}),{status:429,retryAfter:"10"});
  assert.equal(await download({gpx:xml}).blob.text(),xml);
  assert.equal(await download({file:{media_type:"image/png",name:"art.png",base64:"YWJj"}}).blob.text(),"abc");
  assert.throws(()=>download({file:{name:"../art.png"}}));
});
test("structured response and size bound",async()=>{
  const send=body=>createClient({fetch:async()=>new Response(body)})("analyze",{gpx:xml},{allowUpload:true});
  assert.equal((await send('{"source":{"service":"GPX Toys"},"summary":{"points":11}}')).summary.points,11);
  await assert.rejects(send("x".repeat(4194305)),{code:"limit"});
  await assert.rejects(send("{}"),{code:"response"});
});
