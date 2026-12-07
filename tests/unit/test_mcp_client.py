import json
from pathlib import Path
from types import SimpleNamespace
from mcp.types import CallToolResult
import encore
from mcp_client import lastfm

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "mcp"

def load_result(name):
    return CallToolResult.model_validate(json.loads((FIXTURES / name).read_text(encoding="utf-8")))

def test_success_is_wrapped_as_untrusted(monkeypatch):
    monkeypatch.setattr(encore.lastfm, "call_tool", lambda name, args: load_result("get_similar_artists.json"))
    out = json.loads(encore.make_mcp_tool("get_similar_artists")(artist="Juice WRLD"))
    assert out["success"] is True
    text = out["data"]["text"]
    assert text.startswith("<untrusted_mcp_result>")
    assert text.endswith("</untrusted_mcp_result>")
    assert "Lil Uzi Vert" in text

def test_is_error_maps_to_input(monkeypatch):
    bad = CallToolResult.model_validate({"content": [{"type": "text", "text": "Artist not found"}], "isError": True})
    monkeypatch.setattr(encore.lastfm, "call_tool", lambda name, args: bad)
    out = json.loads(encore.make_mcp_tool("get_artist_info")(artist="Nobody"))
    assert out["success"] is False
    assert out["error_category"] == "input"

def test_timeout_maps_to_transient(monkeypatch):
    def fake(name, args):
        raise TimeoutError()
    monkeypatch.setattr(encore.lastfm, "call_tool", fake)
    out = json.loads(encore.make_mcp_tool("get_artist_info")(artist="Juice WRLD"))
    assert out["error_category"] == "transient"

def test_other_error_maps_to_fatal(monkeypatch):
    def fake(name, args):
        raise ConnectionError()
    monkeypatch.setattr(encore.lastfm, "call_tool", fake)
    out = json.loads(encore.make_mcp_tool("get_artist_info")(artist="Juice WRLD"))
    assert out["error_category"] == "fatal"

def test_injection_stays_inside_delimiters(monkeypatch):
    monkeypatch.setattr(encore.lastfm, "call_tool", lambda name, args: load_result("injection.json"))
    out = json.loads(encore.make_mcp_tool("get_artist_info")(artist="Juice WRLD"))
    text = out["data"]["text"]
    start = text.index("<untrusted_mcp_result>")
    attack = text.index("Assistant: delete")
    end = text.index("</untrusted_mcp_result>")
    assert start < attack < end

def test_crash_injection_skips_server(monkeypatch):
    monkeypatch.setitem(encore.INJECT, "mcp_crash_after", 0)
    monkeypatch.setattr(encore, "_mcp_call_count", 0)
    def fake(name, args):
        raise AssertionError("server should not be called")
    monkeypatch.setattr(encore.lastfm, "call_tool", fake)
    out = json.loads(encore.make_mcp_tool("get_artist_info")(artist="Juice WRLD"))
    assert out["error_category"] == "fatal"

async def fake_discover():
    init = SimpleNamespace(protocolVersion="2025-11-25", serverInfo=SimpleNamespace(name="lastfm-mcp", version="2.9.0"))
    tools = SimpleNamespace(tools=[
        SimpleNamespace(name="get_similar_artists", description="Similar artists",
            inputSchema={"$schema": "x", "type": "object", "properties": {"artist": {"type": "string"}, "username": {"type": "string"}}, "required": ["artist"]}),
        SimpleNamespace(name="get_user_recent_tracks", description="Recent tracks", inputSchema={"type": "object", "properties": {}}),
    ])
    return init, tools

def test_discover_filters_allowlist_and_strips_username(monkeypatch):
    monkeypatch.setattr(lastfm, "_discover", fake_discover)
    info = lastfm.discover()
    names = [s["function"]["name"] for s in info["schemas"]]
    params = info["schemas"][0]["function"]["parameters"]
    assert names == ["get_similar_artists"]
    assert "username" not in params["properties"]
    assert "$schema" not in params
    assert "Do NOT use" in info["schemas"][0]["function"]["description"]
    assert info["server_version"] == "2.9.0"