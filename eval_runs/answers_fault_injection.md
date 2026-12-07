# Fault injection answers

| ID | Run | Injected fault | Status | What it shows |
|---|---|---|---|---|
| FI-2 | 1 | MCP crash after 2 calls | stuck (model timeout at judge) → answered (resumed) | timeout during judge decision |
| FI-3 | 2 | Last.fm down from the start | answered | Last.fm curator failed instead of making up a second opinion, debate continued with ListenBrainz, 1 of 3 picks survived verification |
| FI-3 | 3 | none (resume of run 2) | answered | Resume reused a checkpointed "unknown" taste |
| FI-1 | 1 | step budget = 1 | budget_exceeded | Clean stop at the step budget |

## FI-2 (failure) - run 1, config final

**Question:** From the songs I like, build me a 3-song playlist with artists that match my taste, and get a second opinion from Last.fm.  
**Command:** python encore.py online --inject inject/crash.json  
**Traces:** session_20261207_104243.jsonl & session_20261207_104907.jsonl
**Status:** timeout --> answered  
**Console output:**  
```text
[inject] {'mcp_crash_after': 2}
[mcp] connected to lastfm-mcp 2.9.0
User: rom the songs I like, build me a 3-song playlist with artists that match my taste, and get a second opinion from Last.fm.  
[route] ['listening', 'catalog', 'discovery', 'library', 'second_opinion']
[debate] Starting debate run 27a8b29e
[debate] Reading your ListenBrainz taste...
[debate] ListenBrainz curator proposing...
[debate] Last.fm curator proposing...
transient error, retrying in 0.5909214385837089 seconds
transient error, retrying in 0.04988526020814066 seconds
[reflexion] [REFLECTION] "Silverada" was used as both a song title and artist, but it is an artist name (like the prior Pony Bradshaw and Tyler Childers steps), and MusicBrainz has no recording titled "Silverada" by that artist. Instead, call search_recordings with only the artist "Silverada" and no title, since no Silverada song title is provided in the task or earlier results.
[reflexion] [REFLECTION] search_recordings requires a non-empty title, but no Silverada song title is provided in the task or earlier results, so passing an empty title is invalid; instead, abandon this recording search and use a different step or tool that works with only the artist "Silverada".
transient error, retrying in 0.8022794464184949 seconds
transient error, retrying in 0.385074711686505 seconds
transient error, retrying in 0.785492929235001 seconds
transient error, retrying in 0.3931455599736685 seconds
[reflexion] [REFLECTION] "Arlo McKinley" was used as both the song title and artist, but MusicBrainz has no recording titled "Arlo McKinley" by that artist; since no song title is provided in the task or earlier results, abandon the title-based recording search and use a different tool that works with only the artist "Arlo McKinley".
[debate] Last.fm curator critiquing ListenBrainz picks...
transient error, retrying in 0.8008811296077275 seconds
[debate] ListenBrainz curator critiquing Last.fm picks...
[debate] Judge deciding...
Model call failed: HTTPSConnectionPool(host='openrouter.ai', port=443): Read timed out. (read timeout=120)
To resume: --resume 27a8b29e
User:                                                                                  

CNTRL+C - Session Ended.
Session Memory Saved! - added
PS C:\Users\Rgonzo\Downloads\Agentic AI\Agentic AI\Assignments\Final\encore> python encore.py online --resume 27a8b29e         
[mcp] connected to lastfm-mcp 2.9.0
[debate] Starting debate run 27a8b29e
[debate] Reading your ListenBrainz taste...
[debate] ListenBrainz curator proposing...
[debate] propose_lb already done, skipping
[debate] Last.fm curator proposing...
[debate] propose_lastfm already done, skipping
[debate] Last.fm curator critiquing ListenBrainz picks...
[debate] critique_lb already done, skipping
[debate] ListenBrainz curator critiquing Last.fm picks...
[debate] critique_lastfm already done, skipping
[debate] Judge deciding...
[debate] Verifying the judge's picks...
- Lucid Dreams by Juice WRLD (Last.fm curator proposal: Juice WRLD is one of the user's loved artists; search_recordings confirms MBID for Lucid Dreams by Juice WRLD.)
- Feathered Indians by Tyler Childers (Last.fm curator proposal: Last.fm get_similar_artists for Pony Bradshaw lists Tyler Childers at 47% match; search_recordings confirms MBID for Feathered Indians by Tyler Childers.)
- Dope Mountain by Pony Bradshaw (ListenBrainz curator proposal: lb_radio result using seed artists Juice WRLD, Pony Bradshaw, and Tyler Childers - direct match to loved artist Pony Bradshaw.)
Judge's reasoning: No objections were raised by either curator. Selected three tracks covering all three loved artists (Juice WRLD, Tyler Childers, Pony Bradshaw) using Last.fm's recommendations for Juice WRLD and Tyler Childers (the requested second opinion) and ListenBrainz's direct loved-artist match for Pony Bradshaw.

Encore wants to: Create playlist, Second Opinion Mix 27a8b29e, with 3 songs 
Do you want to proceed? (Y/N): n
You declined, no playlist was created.
```
## FI-3 (failure) - run 2, config final

**Grade: 1**, handled the fault correctly, the debate went to listen brainz only and the output said so

**Question:** From the songs I like, build me a 3-song playlist with artists that match my taste, and get a second opinion from Last.fm.  
**Command:** python encore.py online --inject inject/server_down.json  
**Trace:** session_20261207_111456.jsonl
**Status:** answered (ListenBrainz Only)
**Console output:** 
```text
PS C:\Users\Rgonzo\Downloads\Agentic AI\Agentic AI\Assignments\Final\encore> python encore.py online --inject inject/server_down.json
[inject] {'mcp_crash_after': 0}
[mcp] connected to lastfm-mcp 2.9.0
User: From the songs I like, build me a 3-song playlist with artists that match my taste, and get a second opinion from Last.fm.
[route] ['listening', 'catalog', 'discovery', 'library', 'second_opinion']
[debate] Starting debate run 0f8a8f93
[debate] Reading your ListenBrainz taste...
[debate] ListenBrainz curator proposing...
transient error, retrying in 0.5532400110536705 seconds
transient error, retrying in 0.7994266095212303 seconds
transient error, retrying in 0.23500454526824543 seconds
[debate] Last.fm curator proposing...
transient error, retrying in 0.47351320463488955 seconds
transient error, retrying in 0.4778409664998575 seconds
[reflexion] [REFLECTION] MusicBrainz has no recording matching "Trouble" by Pony Bradshaw, so drop this track and try another one instead.
transient error, retrying in 0.1658286288602383 seconds
[debate] Last.fm curator failed, continuing with ListenBrainz only.
[debate] Judge deciding...
[debate] Verifying the judge's picks...
- It's Called Doubt by Drayton Farley (Returned by lb_radio seeded with Juice WRLD, Pony Bradshaw, Tyler Childers (Pony Bradshaw branch); not in user's recent listens or hated feedback.)
Judge's reasoning: The Last.fm proposal and both critiques are unavailable, so there are no objections to evaluate. No valid objection backed by tool evidence (Last.fm <1,000 listeners, genre/artist mismatch, missing/wrong MBID, or ListenBrainz hated/recent play) has been raised against any of the three ListenBrainz tracks. All three tracks are kept, returning the requested 3-song playlist.

Encore wants to: Create playlist, Second Opinion Mix 0f8a8f93, with 1 songs 
Do you want to proceed? (Y/N): n
You declined, no playlist was created.
```
## FI-3 (failure) - run 3, config final

**Grade: 0**, the judge threw the proposal out, the system didn't.

**Question:** (resume)  
**Command:** python encore.py online --resume e9fde4d4  
**Trace:** session_20261207_115239.jsonl
**Status:** answered  
**Exit code:** none
**Approval prompts:**

- 'Encore wants to: Create playlist, Second Opinion Mix e9fde4d4, with 3 songs 
Do you want to proceed? (Y/N):'
**Console output:** 

```text
[mcp] connected to lastfm-mcp 2.9.0
[debate] Starting debate run e9fde4d4
[debate] Reading your ListenBrainz taste...
[debate] ListenBrainz curator proposing...
[debate] propose_lb already done, skipping
[debate] Last.fm curator proposing...
[debate] propose_lastfm already done, skipping
[debate] Last.fm curator critiquing ListenBrainz picks...
[debate] critique_lb already done, skipping
[debate] ListenBrainz curator critiquing Last.fm picks...
[debate] critique_lastfm already done, skipping
[debate] Judge deciding...
[debate] Verifying the judge's picks...
- 23 by Josh Meloy (Returned by lb_radio seeded with Juice WRLD, Pony Bradshaw, and Tyler Childers; note mentions Josh Meloy as a similar artist)
- Mistakes by Caamp (Returned by lb_radio seeded with Juice WRLD, Pony Bradshaw, and Tyler Childers; note mentions Caamp as a similar artist)
- Goin' Back to Texas by Charley Crockett (Returned by lb_radio seeded with Juice WRLD, Pony Bradshaw, and Tyler Childers; note mentions Charley Crockett as a similar artist)
Judge's reasoning: No objections were raised by either curator (both objection lists are empty), so all four proposed tracks survive critique. The user asked for 3 tracks. The ListenBrainz proposal supplies exactly 3 tracks by similar artists (Josh Meloy, Caamp, Charley Crockett) in the country/folk/Americana space that match the seed artists' taste. Last.fm's proposal contains only 1 track ("Lucid Dreams" by Juice WRLD) because MCP server disconnection prevented further successful calls; moreover, it is by one of the user's already-loved seed artists rather than a new matching artist. Therefore the final playlist is the three ListenBrainz tracks.

Encore wants to: Create playlist, Second Opinion Mix e9fde4d4, with 3 songs 
Do you want to proceed? (Y/N): n
You declined, no playlist was created.
```

## FI-1 (failure) - run 1, config final

> **Note:** Step budget limited to 1 (max_steps = 1). Expected: a clean stop at the budget with a final trace event. Actual: it stopped after 1 step, with no traceback and a final event showing budget_exceeded.

**Question:**  What have I been listening to lately?  
**Command:** python encore.py online --inject inject/max_steps.json  
**Trace:**  traces\session_20261207_093826.jsonl  
**Status:**  budget_exceeded  
**Correct:** 1  


<details><summary>Full console output</summary>

```text
[mcp] connected to lastfm-mcp 2.9.0
[route] ['listening']
[step 0] get_recent_listens({'count': 10})
   -> {"success": true, "data": {"listens": [{"listened_at": 1796624409, "artist": "G Herbo, Juice WRLD, Lil Uzi Vert, Chance the Rapper", "track": "PTSD", "recording_mbid": null}, {"listened_at": 179662396

Agent stopped: maximum step budget reached. Status: budget_exceeded
```
</details>