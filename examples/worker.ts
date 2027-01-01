import { parseGpx } from "gpx-toys";
// A Worker receives the file. Only call this endpoint after the user approves that transfer.
export default {
  async fetch(request:Request):Promise<Response> {
    if(request.method!=="POST" || request.headers.get("X-Route-Consent")!=="yes")
      return new Response(null,{status:403});
    const size=Number(request.headers.get("Content-Length"));
    if(!size || size>1048576) return new Response(null,{status:413});
    try {
      const {points,distanceM}=parseGpx(await request.text());
      return Response.json({points,distanceM},{headers:{"Cache-Control":"no-store"}});
    } catch {return new Response(null,{status:422});}
  }
};
