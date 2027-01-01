# GPX Toys for TypeScript

Parse GPX locally in Node 22+ or a browser bundle. Use the typed client to call [59 REST operations](https://gpx.toys/developers). ESM.

```sh
npm install gpx-toys
```

```ts
import { parseGpx, readGpx, call, download } from "gpx-toys";
const { xml, track } = await readGpx(file); // A File or Blob chosen locally
console.log(track.points, track.distanceM);
if (userApproved) {
  const result = await call("poster", { gpx: xml, theme: "dark" }, { allowUpload: true });
  const { name, blob } = download(result);
}
```

[npm registry](https://www.npmjs.com/package/gpx-toys) · [Download version 0.1.0](https://github.com/AG-ITAcademy/gpx-toys-integrations/releases/download/v0.1.0/gpx-toys-0.1.0.tgz)

Use parseGpx(xml) for strings. Local parsing accepts tracks, routes and waypoints. Distance uses a spherical approximation and skips gaps between segments. It checks structure and coordinate bounds, without full schema validation. Keep the original XML to preserve extensions.

Call remotely only with informed permission. Use Node or a trusted, same-origin server adapter with createClient({baseURL}) in the browser. The service restricts browser origins. Never forward arbitrary paths. Provider tools also require separate allow_external consent. Requests are limited to 1 MiB JSON, responses to 4 MiB. The client sends a fixed typescript label for aggregate counts. Pass a custom fetch with DNT set to 1 to opt out. GpxError carries code, status and optional retryAfter. Treat downloaded files as attachments. Never inject output into HTML.

[Next.js, Workers and agent examples](https://github.com/AG-ITAcademy/gpx-toys-integrations/tree/main/examples) · [Privacy](https://gpx.toys/privacy) · MIT
