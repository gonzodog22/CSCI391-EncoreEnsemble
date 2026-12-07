# Fault injection answers

| ID | Run | Injected fault | Status | What it shows |
|---|---|---|---|---|
| D2 | 1 | MCP crash after 2 calls | timeout | Crashed during judge decision|
| D2 | 2 | MCP crash (never fired) | timeout | A ListenBrainz outage used up the time limit |
| D2 | 3 | none (resume of run 2) | answered | Resume reused a checkpointed "unknown" taste |
| FI-1 | 1 | step budget = 1 | budget_exceeded | Clean stop at the step budget |

## D2 (feature) - run 1, config final

**Question:** From the songs I like, build me a 3-song playlist with artists that match my taste, and get a second opinion from Last.fm.  
**Command:** python encore.py online --inject inject/crash.json  
**Trace:** session_20261207_100449.jsonl
**Status:** timeout  
**Console output:**  
```text
    [inject] {'mcp_crash_after': 2}
    [mcp] connected to lastfm-mcp 2.9.0
    User: From the songs I like, build me a 3-song playlist with artists that match my taste, and get a second opinion from Last.fm.
    [route] ['listening', 'discovery', 'library', 'catalog', 'second_opinion']
    [debate] Starting debate run 3e1d704b
    [debate] Reading your ListenBrainz taste...
    [debate] ListenBrainz curator proposing...
    [debate] Last.fm curator proposing...
    transient error, retrying in 0.16634839804717316 seconds
    transient error, retrying in 1.2349052711634398 seconds
    transient error, retrying in 3.9525285629277094 seconds
    [reflexion] [REFLECTION] MusicBrainz has no recording titled "Silverada" by Silverada, so that title isn't available there; try searching recordings with only artist "Silverada" (no title) to find existing tracks, or drop it and use another recording from the similar-artists results.
    [reflexion] [REFLECTION] `search_recordings` requires a non-empty title, so searching by artist alone with an empty title is impossible; since "Silverada" isn't a valid MusicBrainz recording title, drop it and use a recording that already succeeded, such as "All Your'n" by Tyler Childers or "Without You" by The Kid LAROI.
    transient error, retrying in 0.5795976008915583 seconds
    [reflexion] [REFLECTION] This track isn't in MusicBrainz, so drop it and use another recording that already succeeded, such as "Without You" by The Kid LAROI or "All Your'n" by Tyler Childers.
    [debate] Last.fm curator critiquing ListenBrainz picks...
    transient error, retrying in 0.014031155454500732 seconds
    transient error, retrying in 0.5052800349846485 seconds
    [debate] ListenBrainz curator critiquing Last.fm picks...
    [reflexion] [REFLECTION] get_recent_listens doesn't accept a count argument—the {"count": 50} call triggered a string-indexing error, so retry it with no arguments instead.
    [debate] Judge deciding...
    Session Memory Saved! - added
    Traceback (most recent call last):
        ** below this line is a timeout error coming from the chat call to the judge
```
## D2 (feature) - run 2, config final

**Question:** From the songs I like, build me a 3-song playlist with artists that match my taste, and get a second opinion from Last.fm.  
**Command:** python encore.py online --inject inject/crash.json  
**Trace:** session_20261206_232741.jsonl  
**Status:** timeout  
**Exit code:** none (the run timed out before the judge)

**Approval prompts:**

- (none)

**Final answer (as printed):**

```text
None: the run timed out before the judge.
```

<details><summary>Full console output</summary>

```text

```
## D2 (feature) - run 3, config final

**Question:** (resume)  
**Command:** python encore.py online --resume 68444dc9  
**Trace:** session_20261206_233457.jsonl  
**Status:** answered  
**Exit code:** none (the test runner's 5-minute limit fired after the final event)

**Approval prompts:**

- `Encore wants to: Create playlist, Second Opinion Mix 68444dc9, with 3 songs`

**Final answer (as printed):**

```text

```

<details><summary>Full console output</summary>

```text

```
</details>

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