# GPX Toys integrations

Build a trail assistant, compare two race courses or turn a route into a poster. Start with **Paper Pass**, an invented mountain course with 11 track points. All examples use the public [GPX Toys](https://gpx.toys/developers) API or run locally.

| Start here | What you get |
| --- | --- |
| [TypeScript](sdk) · [npm](https://www.npmjs.com/package/gpx-toys) | Local GPX parsing and typed requests for 59 REST operations |
| [Agent examples](examples) | Six hiking integrations, a Next.js poster handler and a Cloudflare Worker |
| [Test data](benchmark) | Six fictional GPX files and 13 reproducible cases |
| [Gradio and MCP](spaces) | Daylight, observed snow, race margins and media exports |

For an MCP client, connect to https://gpx.toys/mcp/outdoors and call gpx_demo with scenario set to hike. The demo uses fictional weather and snow. Always obtain permission before sharing a real file or contacting providers. Never use these tracks for navigation.

## Interactive examples

[GPX Trail Intelligence](https://huggingface.co/spaces/AndreiGheorghiu/gpx-trail-intelligence) · [GPX Activity Studio](https://huggingface.co/spaces/AndreiGheorghiu/gpx-activity-studio) · [GPX Race Intelligence](https://huggingface.co/spaces/AndreiGheorghiu/gpx-race-intelligence) · [Dataset](https://huggingface.co/datasets/AndreiGheorghiu/gpx-toys-benchmark)

The hosted demos use bundled examples, including invented weather, snow and mobile readings. GPX Toys hosts the live MCP profiles. Run the Gradio apps locally to serve the three dedicated tools.

## Licenses

MIT for code and documentation. [CC0 1.0](benchmark/data/LICENSE.txt) for the original fictional data in benchmark/data. These grants exclude GPX Toys branding, hosted services and third-party data. [Privacy](https://gpx.toys/privacy) · [Support](https://gpx.toys/support)
