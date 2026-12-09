# Encore Ensemble — CSCI 391 Final Project

A ListenBrainz music agent that remembers. And a debate agent that makes sure you get the right suggestions.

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

## RESPONSE: ALL TESTS PASSED

## Export Result

11/5/2026: exported my "[Encore] Ragaee Playlist" to spotify. sucessfull export.

Trace: {"ts": "2026-11-06T02:44:10.722391+00:00", "session_id": "20261105_194331", "event": "tool_call", "tool": "export_playlist", "args": {"playlist_mbid": "0d44fe94-777d-4c9f-9dc9-3a898d727555", "service": "spotify"}, "success": true, "error_category": null, "message": null}

## Your README

How to run Encore:
1. Install requirements
2. Copy the env over and fill in the correct API information, encore user id and username
4. "python encore.py online" or "python encore.py offline"
5. log in to your Last.fm account through the link provided, token will be stored after first log in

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
- 1. python -m pip install -r requirements.txt
- 2. use .env and fill in the required information (ids and keys)
- 3. python build_kb.py #for the knowledge base
  - Optional Extra - python -m pytest tests/unit = to check everything passes offline
- 4. run the smoke_test to make sure the MCP is connected: python -m mcp_client.smoke_test
- 5. python encore.py online #offline, --forget, or --now with the date, is also avaliable for testing

## TAGS
- --forget (clears episodic memory/hot state)
- --disable debate (or reflexion or validator) turns off one pattern
- --resume <run_id>> continues a debate that stopped
- --inject inject/server_down.json fakes a failure

# Final Project Additions:

- Multiagent Debate system with validator as a wrapper and reflexion for planning. 
- Adversary: Last.fm agent
- Curator: Listenbrainz agent
- Judge = decides outcome

## Contents
- encore.py = the main agent/single agent ReAct loop, router, tools, memory, approval gate, the debate orchestrator, reflexion, and the validator.
- messages.py = the pydantic message types the debate agents pass -- Track, Proposal, Objection, Critique, Verdict, ValidatorVerdict
- mcp_client/
  - lastfm.py = the Last.fm MCP client, OAuth login and token storage, tool discovery with only 4 tools exposed "get_similar_artists", "get_similar_tracks", "get_artist_info", "get_track_info"
  - smoke_test.py = connection check, logs in, prints server version, and makes a real call to make sure the MCP is connected
- prompts = holds the system prompt and the prompts for the debate pattern
  - system_v1.md = for the main base encore agent, the main agent rules
  - lb_curator.md / lastfm_curator.md = the last_fm and listenbrains prompts for the debate cycle
  - judge.md = the debate judge's prompt: picks the final tracks using only the two proposals if both returned. there are only 4 valid kinds of objections it can raise
  - reflection.md = prompt to diagnose failed steps and provides advice on what to try next, without guessing
  - validator.md = prompt for the validator that runs three checks on the final answer: era/album, taste, and "created" claims.
  - changelog: the changelog marking changes between versions for the whole code (traces inserted where applicable)
- inject/ = for injecting failures and other tests for the evaluation runs (--inject): transient, outage, crash, server_down, max_steps, and poison
  - eval_regression.json / eval_feature.json = the eval request sets (28 regression and 10 feature) each with explicit ideas on what the "answer_must" and "answer_must_not" do.
- eval_runs/ = md's and csv's for the eval test runs on my code (one row per run: status, correct, calls, tokens, cost, latency)
- tests
  - unit/ = offline tests
  - live/ = tests with real connection against the ListenBrainz and MusicBrainz APIs.
  - fixtures/mcp/ = saved Last.fm responses + injection.json which tests a fake response with an injection attack
- traces/ = saved information on previous runs in a json format with tool_calls, token, and latency info
- build_kb.py = builds the knowledge base 
  - kb_text = source docs for the knowledge base

### gitignored
- checkpoints/
- memory/
- etc.

### AI ASSISTANCE:
- The tests, eval_runs, and some code fixes were co-created/ironed out using AI assistance.

## LIMITATIONS:
### Known limitations and misc. fixes - MIDTERM

Known limitations:
The router doesnt have the same context as the main model, so when asking a follow up question with little elaboration, it may not have the tools to execute.  - Fixed with previous message reinjection for the router.

NO_RETRY: Makes sure writes are not retried automatically = idempotency.

Final Answer tool: In a normal loop step, the model sometimes spits out plain text instead of calling a tool. tool_choice is supposed to prevent this by acting as a rule about the reply. If tool_choice names a specific tool, that tool has to be called, and if it's just "required", the model has to call some tool. The provider is responsible for enforcing this, and the provider serving the cheap model doesn't do it often. In testing, the router call that uses one tool (classify_intent), always returned a tool call. The agent loop handles plain-text replies with a flag. When a step returns no tool call, the loop appends a hint, "Reply by calling final_answer", and sets force_final_answer to True. On the next step, the flag makes the loop send only the final_answer tool and schema, so it is the only tool the model can call. If the model still replies in plain text, the loop uses that text as the answer and marks the status as low confidence. Requests where this happens take one or two extra model calls. A fix for this would be to choose a different cheap model whose provider actually enforces the tool_choice parameter.

Router Error: Sometimes the router gives library but not catalog, so there is no way for verify_recordings to be accessed for some tools that need it. I fixed it by forcefully injecting the catalog domain in whenvever library was present.

Cheap model choosing tools: When deciding what tool to choose, even with explicit schema, it takes a few steps of trial and error for this cheaper model to settle on the correct tool. It gets dangerously close to the max step ceiling on some runs.

Model Quirk: When implementing episodic memory, i noticed that the model wrote calls as plain json text, so summarize_session now accepts both depending on what the model chooses.

Different recordings of the same song id: remove_playlist_item falls back onto the title now if it can't find the song with a specific id in a playlist.

### Known limitations and misc. fixes - FINAL
#### MCP
- My MCP server had a different login protocoll: had to add: token_endpoint_auth_method="none", to the payload
- The OAuth token expires, a login prompt can appear mid run
- Every single Last.fm call opems a new connection which makes it take longer
- Last.fm calls are never retried (if it fails it fails)
#### DEBATE
- Debate trigger takes requests that have their own seed rules, so a debate alwasy seeds from loved artists
- The judge is slow, one call took almost 3 minutes and ate 13,864 tokens on the cheap tier
- Last.fm curator uses artist names as song titles
- Verification shrinks the playlist, dropping bad picks from the curators
- The dropped songs print their MBID, not their song/artist names
#### REFLEXION
- Reflection can't see tool schemas, hindering the advice it can give
- error label's are trusted highly, which can lead to answers like 20261207_100449
#### VALIDATOR/playlist rewrite
- things can be made up with going back through after a final_answer
- validator only runs on the main loop and not on the debate
#### MAIN LOOP
- Fatal MCP errors stop the whole request
- There is no tool to list a playlist's tracks

## MCP (Last.fm) ALLOWLIST:
get_similar_artists, get_similar_tracks, get_artist_info,
get_track_info

## REFLEXION:
- Run 171800 = first reflexion success
- Reflexions built off of eachother: the curator retried after taking advice from reflexion 1 but it failed again, so reflection 2 told the curator to abandon it; the accumulation worked. 
- Reflexion was mediocre, it took 2 reflections because searching by title alone wasn't going to find the artist's name, which just exemplifies why reflections need to accumulate
- Added reflexion to the main loop: helps with find_playlist and other functions that make repeated tool calls with bad arguments.

## Testing:
- injection works, user sees a nice message instead of a written answer when 
- server_down (disconnect), transient, crash, and max_steps injection worked and produced expected results.

## Cost:
- changed the judges model to the cheap tier due to timeout issues.
