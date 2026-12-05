import asyncio
import json
from pathlib import Path
from mcp_client.lastfm import make_auth
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client
from mcp import ClientSession
from mcp.client.auth import OAuthClientProvider, TokenStorage
from mcp.client.streamable_http import streamable_http_client
from mcp.shared.auth import OAuthClientInformationFull, OAuthClientMetadata, OAuthToken
import httpx
from pydantic import AnyUrl
from urllib.parse import parse_qs, urlparse

class InMemoryTokenStorage(TokenStorage):
    """Demo In-memory token storage implementation."""

    def __init__(self):
        self.tokens: OAuthToken | None = None
        self.client_info: OAuthClientInformationFull | None = None

    async def get_tokens(self) -> OAuthToken | None:
        """Get stored tokens."""
        return self.tokens

    async def set_tokens(self, tokens: OAuthToken) -> None:
        """Store tokens."""
        self.tokens = tokens

    async def get_client_info(self) -> OAuthClientInformationFull | None:
        """Get stored client information."""
        return self.client_info

    async def set_client_info(self, client_info: OAuthClientInformationFull) -> None:
        """Store client information."""
        self.client_info = client_info

async def handle_redirect(auth_url: str) -> None:
    print(f"Visit: {auth_url}")


async def handle_callback() -> tuple[str, str | None]:
    callback_url = input("Paste callback URL: ")
    params = parse_qs(urlparse(callback_url).query)
    return params["code"][0], params.get("state", [None])[0]

async def main():
    oauth_auth = make_auth()

    async with httpx.AsyncClient(auth=oauth_auth) as http_client:
        # Connect to a streamable HTTP server
        async with streamable_http_client("https://lastfm-mcp.com/mcp", http_client=http_client) as (
            read_stream,
            write_stream,
            _,
        ):
            # Create a session using the client streams
            async with ClientSession(read_stream, write_stream) as session:
                # Initialize the connection
                variable = await session.initialize()
                print(variable.serverInfo)
                print(variable.protocolVersion)
                # List available tools
                tools = await session.list_tools()
                
                print(f"Available tools: {[tool.name for tool in tools.tools]}")

                result = await session.call_tool("get_similar_artists",{"artist": "Juice WRLD", "limit": 5})

                print(f"\n\nget_similar_artists: \n\n {result}")

                save = result.model_dump(mode="json")
                Path("tests/fixtures/mcp").mkdir(parents=True, exist_ok=True)

                with open("tests/fixtures/mcp/get_similar_artists.json", "w", encoding="utf-8") as file:
                    json.dump(save, file, indent=4)

                result = await session.call_tool("get_track_info",{"artist": "Juice WRLD", "track": "Let Me Know (I Wonder Why Freestyle)"})

                print(f"\n\nget_track_info: \n\n {result}")

                save = result.model_dump(mode="json")
                Path("tests/fixtures/mcp").mkdir(parents=True, exist_ok=True)

                with open("tests/fixtures/mcp/get_track_info.json", "w", encoding="utf-8") as file:
                    json.dump(save, file, indent=4)

if __name__ == "__main__":
    asyncio.run(main())