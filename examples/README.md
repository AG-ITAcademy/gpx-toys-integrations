# Six hiking assistants

Start in this folder. Use a fresh Python 3.13 environment for each row so different versions of the MCP protocol library stay isolated. Install defusedxml in each. These examples exercise actual framework tools or graphs without model keys, model charges or automatic provider calls.

| Integration | Install with python -m pip install | Run |
| --- | --- | --- |
| LangGraph | langgraph==1.3.6 defusedxml | python graph_hike.py |
| CrewAI | crewai==1.15.56 defusedxml | python crew_hike.py |
| OpenAI Agents SDK | openai-agents==0.30.0 mcp==1.30.0 defusedxml | python openai_hike.py |
| Microsoft Agent Framework | agent-framework-core==1.29.0 mcp==2.4.1 defusedxml | python microsoft_hike.py |
| Pydantic AI | "pydantic-ai-slim[mcp]==2.85.0" mcp==1.30.0 defusedxml | python pydantic_hike.py |
| Vercel AI SDK | Node 22+, build the SDK first as shown below | node vercel.mjs 5 |

LangGraph branches on an operator decision. CrewAI runs a local tool. The other four also call the fictional GPX Toys MCP demo before selecting a track. The example never sends a personal GPX to a model. Keep tracing disabled for private libraries.

Python accepts --folder followed by a folder of GPX tracks, --km for a target distance and --speed for level speed. Without a folder, the scripts choose between two fictional tracks. The TypeScript example accepts a distance and uses only these samples. For a live forecast, append --weather and confirm in your terminal. GPX Toys receives the selected file and MET Norway receives approximate checkpoints. Review times in UTC. Estimates ignore stops and changing pace.

## Web adapters

```sh
cd ../sdk
npm ci
npm run build
cd ../examples
npm ci
node vercel.mjs 5
```

Install gpx-toys in your own project. Use route.ts in a Next.js app at app/api/poster/route.ts. Send a same-origin POST with a GPX body and X-GPX-Upload set to approved only after a deliberate user action. The Worker in worker.ts returns a summary on the edge when X-Route-Consent is yes. Both require a bounded content length. Protect production handlers with your own access controls and rate limits. For private local processing, use readGpx in the browser instead.
