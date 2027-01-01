import asyncio
from pydantic_ai.mcp import MCPToolset
from hike import ENDPOINT, choose, brief, demo


async def main():
    async with MCPToolset(ENDPOINT,headers={"DNT":"1"}) as server:
        demo(await server.direct_call_tool("gpx_demo",{"scenario":"hike"}))
    print(brief(choose(),"pydantic-ai"))


if __name__=="__main__":
    asyncio.run(main())
