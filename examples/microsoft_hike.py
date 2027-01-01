import asyncio
from agent_framework import MCPStreamableHTTPTool
from hike import ENDPOINT, choose, brief, demo


async def main():
    async with MCPStreamableHTTPTool(name="trails",url=ENDPOINT,static_headers={"DNT":"1"}) as server:
        demo(await server.call_tool("gpx_demo",scenario="hike"))
    print(brief(choose(),"microsoft-agents"))


if __name__=="__main__":
    asyncio.run(main())
