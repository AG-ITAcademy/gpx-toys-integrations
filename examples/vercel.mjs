import {createMCPClient} from "@ai-sdk/mcp";
import {readFile} from "node:fs/promises";
import {createInterface} from "node:readline/promises";
import {createClient,parseGpx} from "gpx-toys";

const mcp=await createMCPClient({transport:{type:"http",url:"https://gpx.toys/mcp/outdoors",headers:{"DNT":"1"}}});
try {
  const result=await mcp.callTool({name:"gpx_demo",arguments:{scenario:"hike"}});
  if(result.isError) throw Error("Demo failed");
  const demo=result.structuredContent??JSON.parse(result.content[0].text);
  if(!demo.fictional) throw Error("Expected fictional demo");
  console.log("Fictional example",demo.title,demo.summary);
} finally { await mcp.close(); }

const choices=await Promise.all(["pass","detour"].map(async name=>{
  const gpx=await readFile(new URL("../benchmark/data/"+name+".gpx",import.meta.url),"utf8");
  return {name,gpx,km:parseGpx(gpx).distanceM/1000};
}));
const goal=Number(process.argv[2]||5);
if(!Number.isFinite(goal)||goal<=0) throw Error("Enter a positive distance in km");
const route=choices.sort((a,b)=>Math.abs(a.km-goal)-Math.abs(b.km-goal))[0];
const hours=route.km/4;
const start=new Date(Math.ceil(Date.now()/3600000)*3600000);
console.log(route.name,route.km.toFixed(2),"km, finish at 4 km/h",new Date(+start+3600000*hours).toISOString());
if(process.argv.includes("--weather")){
  const rl=createInterface({input:process.stdin,output:process.stdout});
  try {
    if(await rl.question("Send the sample to GPX Toys and rounded locations to MET Norway? Type SEND: ")==="SEND"){
      const call=createClient({fetch:(url,init)=>fetch(url,{...init,headers:{...init.headers,"X-GPX-Client":"vercel-ai"}})});
      const result=await call("route_conditions",{gpx:route.gpx,duration_hours:hours,start_time:start.toISOString(),allow_external:true},{allowUpload:true});
      const {finish,dark_checkpoints,max_wind_kmh,min_temperature_c}=result.report.departures[0];
      console.log({finish,dark_checkpoints,max_wind_kmh,min_temperature_c},result.report.provider_url,result.report.licence,result.warnings);
    }
  } finally {rl.close();}
}
