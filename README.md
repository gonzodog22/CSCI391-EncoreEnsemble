# Encore — CSCI 391 Midterm/Final Project

A ListenBrainz music agent that remembers. And a debate agent that makes sure you get the right suggestions.

```
encore.py            the starter: complete every TODO (Part 8)
prompts/             procedural memory: system_v1.md (700-word limit) and CHANGELOG.md
traces/              one JSONL trace per session (Part 6)
memory_examples/     runnable examples and guides for every memory store (see its README)
tests/unit/          48 offline tests of the provided tools and helpers
tests/live/          28 tests against the real ListenBrainz and MusicBrainz APIs:
  test_live_apis.py        14  the provided tools, end to end (read-only)
  test_live_endpoints.py   10  every endpoint your Part 3 tools call (read-only)
  test_live_writes.py       4  write round trips on your account (opt-in, restored)
.env.example         copy to .env and fill in
```

## Setup

```
python -m pip install -r requirements.txt
cp .env.example .env            # Windows PowerShell: copy .env.example .env
python -m pytest tests/unit     # should pass before you change anything
```

## Tests

```
python -m pytest tests/unit     # offline: fake network and clock, under a second
python -m pytest tests/live     # real APIs, read-only, about a minute
python -m pytest                # both
```

`test_live_endpoints.py` is executable documentation: each test shows the URL,
parameters, and response shape one of your tools depends on. The LB Radio and
popularity tests need `LISTENBRAINZ_TOKEN`: ListenBrainz refuses anonymous calls
to those endpoints (HTTP 401), so your tools must send the token there too.


## RESPONSE: ALL TESTS PASSED

### Write round trips (opt-in)

```
ENCORE_WRITE_TESTS=1 python -m pytest tests/live/test_live_writes.py -v
# PowerShell:  $env:ENCORE_WRITE_TESTS=1; python -m pytest tests/live/test_live_writes.py -v
```

These use your token on `LISTENBRAINZ_USER`. They create a private playlist titled
`[Encore test] …`, add and remove a track, and delete it; then love one recording,
clear it, and restore whatever feedback you had before. Cleanup runs even when a
test fails, and leftover `[Encore test]` playlists are deleted on the next run.
If a test prints `CLEANUP FAILED`, fix that item by hand on listenbrainz.org.

### Export: manual check (not automated)

Exporting creates a real playlist in Spotify or Apple Music that no test can
remove, so check it once by hand after `export_playlist` works:

1. In ListenBrainz settings, confirm the service is connected with playlist permission.
2. Ask Encore to make a two-song playlist, then to export it; approve the prompt.
3. Confirm the playlist appears in your Spotify or Apple Music library, then delete it there.
4. Disconnect the service in ListenBrainz and export again: Encore must report a
   `fatal` error that tells you what to fix, and must not retry.

Record the date and result in your README.
## Export Result

11/5/2026: exported my "[Encore] Ragaee Playlist" to spotify. sucessfull export.

Trace: {"ts": "2026-11-06T02:44:10.722391+00:00", "session_id": "20261105_194331", "event": "tool_call", "tool": "export_playlist", "args": {"playlist_mbid": "0d44fe94-777d-4c9f-9dc9-3a898d727555", "service": "spotify"}, "success": true, "error_category": null, "message": null}


You can also open a test file and press VS Code's Run button. The live tests skip
with a reason if the APIs can't be reached. Don't run them during class:
MusicBrainz limits requests per IP address, and the class shares one on campus.

These tests cover the provided code and must keep passing. If you change a
provided function on purpose, update its tests and explain why in this README.
Add tests for the tools you write in the same two layers.

## Your README

How to run Encore:
1. Install requirements
2. Copy the env over and fill in the correct API information, encore user id and username
3. "python encore.py online" or "python encore.py offline"

Retrieval: all outputs are saved in results/

## Memory Design
- Working Memory: the current messages list plus the hot state, stored in the hot-state file store, contians the current active playlist, last artist, last recording, and session preferences. When the context is past the token budget, the older messages are summarized/compacted. The latest message isnt cut to prevent against loosing vital context. 
- Episodic Memory: at the end of a session, a summary is made of all the decisions, open threads, key facts, errors, and topics, and is checked against the transcript by the quality check function which scores it and flags it if the quality is poor. the score function is (0.6 * similarity + 0.4 * recency) * weight.
- Long-Term preferences: likes and dislikes that get saved out of the retention function. Injected at the beginning of every session with the other episodic memory types.
- Semantic Memory: the knowledge base of all of the ListenBrainz/MusicBrainz/my custom glossary docs. Accessable through search_music_knowlege
- Procedural Memory: The system prompt, rules, and few-shot examples all stored in prompts/system_v1.md

## Retention and Deduplication
- TTL = 90 days, with a cap of 50 summaries. Past the limit the oldest summaries are condensed into the long-term preferences if they qualify, then removed. Runs at the start of each session and takes the time and date for its log.
- Recency = max(0, min(1,1-age_days/90)), ranges from 1 to 0, with zero being 90 days. 
- Deduplication threashold = 0.93. when a new summary has a similarity that is > 0.93 to an existing one, they are merged

Embedding model:
all-MiniLM-L6-v2, just like the chapter 7 example. Runs locally for free and fast enough in testing.

## How to run:
- 1. Python -m pip install -r requirements.txt
- 2. use .env.example and fill in the required information (ids and keys)
- 3. python build_kb.py #for the knowledge base
- 4. python encore.py online #offline, --forget, or --now with the date, is also avaliable for testing


# Known limitations and misc. fixes

Known limitations:
The router doesnt have the same context as the main model, so when asking a follow up question with little elaboration, it may not have the tools to execute.  - Fixed with previous message reinjection for the router.

NO_RETRY: Makes sure writes are not retried automatically = idempotency.

Final Answer tool: In a normal loop step, the model sometimes spits out plain text instead of calling a tool. tool_choice is supposed to prevent this by acting as a rule about the reply. If tool_choice names a specific tool, that tool has to be called, and if it's just "required", the model has to call some tool. The provider is responsible for enforcing this, and the provider serving the cheap model doesn't do it often. In testing, the router call that uses one tool (classify_intent), always returned a tool call. The agent loop handles plain-text replies with a flag. When a step returns no tool call, the loop appends a hint, "Reply by calling final_answer", and sets force_final_answer to True. On the next step, the flag makes the loop send only the final_answer tool and schema, so it is the only tool the model can call. If the model still replies in plain text, the loop uses that text as the answer and marks the status as low confidence. Requests where this happens take one or two extra model calls. A fix for this would be to choose a different cheap model whose provider actually enforces the tool_choice parameter.

Router Error: Sometimes the router gives library but not catalog, so there is no way for verify_recordings to be accessed for some tools that need it. I fixed it by forcefully injecting the catalog domain in whenvever library was present.

Cheap model choosing tools: When deciding what tool to choose, even with explicit schema, it takes a few steps of trial and error for this cheaper model to settle on the correct tool. It gets dangerously close to the max step ceiling on some runs.

Model Quirk: When implementing episodic memory, i noticed that the model wrote calls as plain json text, so summarize_session now accepts both depending on what the model chooses.

Different recordings of the same song id: remove_playlist_item falls back onto the title now if it can't find the song with a specific id in a playlist.



#Final Project Additions:

- Multiagent Debate system with validator as a wrapper and reflexion for planning. 
- Adversary: Last.fm agent
- Curator: Listenbrainz agent
- Judge = decides outcome

## AI ASSISTANCE:
- The tests, eval_runs, and some code fixes were co-created/ironed out using AI assistance.

##LIMITATIONS:
- My MCP server had a different login protocoll: had to add: token_endpoint_auth_method="none", to the payload

MCP (Last.fm) ALLOWLIST:
get_similar_artists, get_similar_tracks, get_artist_info,
get_track_info

- REFLEXION:
- Run 171800 = first reflexion success
- Reflexions built off of eachother: the curator retried after taking advice from reflexion 1 but it failed again, so reflection 2 told the curator to abandon it; the accumulation worked. 
- Reflexion was mediocre, it took 2 reflections because searching by title alone wasn't going to find the artist's name, which just exemplifies why reflections need to accumulate
- Added reflexion to the main loop: helps with find_playlist and other functions that make repeated tool calls with bad arguments.

- Testing:
- injection works, user sees a nice message instead of a written answer when 
- server_down (disconnect), transient, crash, and max_steps injection worked and produced expected results.

Cost:
- changed the judges model to the cheap tier due to timeout issues.
g -Path traces\session_20261206_171800.jsonl  -Pattern '"reflection'

traces\session_20261206_171800.jsonl:26:{"ts": "2026-12-07T00:19:08.808023+00:00", 
"session_id": "20261206_171800", "event": "reflection", "run_id": "c8853498", "agent": 
"lastfm_curator", "stage": "propose_lastfm", "trigger": "resource", "failed_step": 
"search_recordings({\"title\": \"Silverada\", \"artist\": \"Silverada\", \"limit\": 
5})", "reflection": "[REFLECTION] MusicBrainz has no recording titled 
\u201cSilverada\u201d by artist \u201cSilverada\u201d; retry with just the title and no 
artist filter, or choose a different track from Pony Bradshaw or Tyler Childers.", 
"count": 1}
traces\session_20261206_171800.jsonl:39:{"ts": "2026-12-07T00:19:42.906521+00:00", 
"session_id": "20261206_171800", "event": "reflection", "run_id": "c8853498", "agent": 
"lastfm_curator", "stage": "propose_lastfm", "trigger": "resource", "failed_step": 
"search_recordings({\"title\": \"Silverada\", \"artist\": \"\", \"limit\": 5})", 
"reflection": "[REFLECTION] MusicBrainz has no recording titled \u201cSilverada\u201d 
at all, even without an artist filter, so the title itself is invalid; abandon it and 
search for a different track such as one by Tyler Childers, Sturgill Simpson, or Colter 
Wall.", "count": 2}
