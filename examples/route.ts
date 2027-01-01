// Next.js app/api/poster/route.ts. Only expose this handler with your own rate limits.
import {call,download,GpxError,parseGpx} from "gpx-toys";
export async function POST(request:Request) {
  const length=Number(request.headers.get("content-length"));
  if(!length || length>1048576) return new Response(null,{status:413});
  if(request.headers.get("origin")!==new URL(request.url).origin ||
      request.headers.get("X-GPX-Upload")!=="approved") return new Response(null,{status:403});
  try {
    const gpx=await request.text();
    parseGpx(gpx);
    const {blob}=download(await call("poster",{gpx},{allowUpload:true,signal:request.signal}));
    return new Response(blob,{headers:{"Content-Disposition":"attachment; filename=poster.png",
      "Content-Type":"image/png","Cache-Control":"no-store","X-Content-Type-Options":"nosniff"}});
  } catch(e) {return new Response(null,{status:e instanceof GpxError ? (e.status || (e.code==="input"?422:502)):500});}
}
