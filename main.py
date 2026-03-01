from dedalus_mcp import MCPServer, tool


@tool(description="Basic health check that returns pong")
def ping(message: str = "pong") -> str:
    return f"pong: {message}"


server = MCPServer("dedalus-mcp")
server.collect(ping)


if __name__ == "__main__":
    import asyncio

    asyncio.run(server.serve())
