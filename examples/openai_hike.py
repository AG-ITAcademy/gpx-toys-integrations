import asyncio
from agents.mcp import MCPServerStreamableHttp
from hike import ENDPOINT, choose, brief, demo


async def main():
    async with MCPServerStreamableHttp(params={"url":ENDPOINT,"headers":{"DNT":"1"}},client_session_timeout_seconds=45) as server:
        demo(await server.call_tool("gpx_demo",{"scenario":"hike"}))
    print(brief(choose(),"openai-agents"))


if __name__=="__main__":
    asyncio.run(main())
