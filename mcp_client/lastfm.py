import json
import asyncio
from pathlib import Path
from mcp import ClientSession
from mcp.client.auth import OAuthClientProvider, TokenStorage
from mcp.client.streamable_http import streamable_http_client
from mcp.shared.auth import OAuthClientInformationFull, OAuthClientMetadata, OAuthToken
import httpx
from pydantic import AnyUrl
from urllib.parse import parse_qs, urlparse

SERVER_URL = "https://lastfm-mcp.com/mcp"

ALLOWLIST = ["get_similar_artists", "get_similar_tracks", "get_artist_info", "get_track_info"]

DO_NOT_USE={"get_similar_artists": "Do NOT use this for checking weater the user has heard an artist(that's Listenbrainz since it has the users account linked), not for getting MBID's", "get_similar_tracks": "Do NOT use this unless you have both an artist and a track name", "get_artist_info": "Do NOT use this for confirming weather a recording exists (instead use verify_recordings)", "get_track_info": "Do NOT use this for deciding weather the user has heard a track (use ListenBrainz)."}
async def handle_redirect(auth_url: str) -> None:
    print(f"Visit: {auth_url}")


async def handle_callback() -> tuple[str, str | None]:
    callback_url = input("Paste callback URL: ")
    params = parse_qs(urlparse(callback_url).query)
    return params["code"][0], params.get("state", [None])[0]

class FileTokenStorage(TokenStorage):
    def __init__(self, path):
        self.path = Path(path)
    def _load(self):
        if self.path.exists():
            with open(self.path, encoding="utf-8") as file:
                return json.load(file)
        return {}
    def _save(self, data):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path,"w", encoding="utf-8") as file:
                json.dump(data, file, indent=2)
    async def get_tokens(self):
        data = self._load()
        if "tokens" in data:
            return OAuthToken.model_validate(data["tokens"])
        return None
    async def set_tokens(self, tokens):
        data = self._load()
        data["tokens"] = tokens.model_dump(mode="json")
        self._save(data)

    async def get_client_info(self):
        data = self._load()
        if "client_info" in data:
            return OAuthClientInformationFull.model_validate(data["client_info"])
        return None
    async def set_client_info(self, client_info):
        data = self._load()
        data["client_info"] = client_info.model_dump(mode="json")
        self._save(data)

def make_auth():
    oauth_auth = OAuthClientProvider(
            server_url="https://lastfm-mcp.com",
            client_metadata=OAuthClientMetadata(
                client_name="Encore",
                redirect_uris=[AnyUrl("http://localhost:3000/callback")],
                grant_types=["authorization_code", "refresh_token"],
                response_types=["code"],
                token_endpoint_auth_method="none",
            ),
            storage=FileTokenStorage(".mcp_auth/lastfm.json"),
            redirect_handler=handle_redirect,
            callback_handler=handle_callback,
        )
    return oauth_auth
