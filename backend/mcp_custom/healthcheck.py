
import logging
from mcp.server.fastmcp import FastMCP

logging.basicConfig(level=logging.INFO)

print("[1] Python script started", flush=True)

mcp = FastMCP(
    "BebeMomo",
    host="127.0.0.1",
    port=8001,
    stateless_http=True,
    json_response=True
)

print("[2] MCP server initialized", flush=True)


@mcp.tool()
def hello(name: str = "BebeMomo") -> str:
    """MCP 서버 연결 테스트"""
    return f"Hello, {name}!"


if __name__ == "__main__":
    print("[3] Starting BebeMomo MCP Server", flush=True)
    print("Endpoint: http://localhost:8001/mcp", flush=True)

    mcp.run(transport="streamable-http")
