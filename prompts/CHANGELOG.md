# System prompt changelog

## v1
- Initial version.

## v1.1
- Added tool definitions overtime while working through the first half of schema and tools.
## v1.2
- Updated to include heads-up reminders about memory injection. ex: "relevant past sessions"
- Added "NEVER reply in plain text". The model was skipping formatting on its responses. Possibly due to the cheap model not being very bright.
## v1.3
- Removed "find_playlists before create_playlist". create_playlist checks for duplicates itself.
- Added a section for the "Long-term preferences".
- Updated the rule that helps decypher which tool to use over another to match the current setup; more clear and concise.
- Corrected spelling errors
- Added the rule for the model to determine if a write succeded only by the result of the call.

## Debate Version

## v2.0
- Added the introductory prompts for the enhanced ensemble agent debate pattern.
- Both curator and judge prompts added

## v2.1
- Added the debate pattern to the encore loop
- Run 94eae2d6 shows that the judge overruled/refuted a bad 25-listener baed objection 

## v2.2
- After the first successful debate run, I changed teh judge and lastfm_curator .md's to not be as strict/overreaching in comparing tracks

## v2.3
- Added a reflection prompt, stating its purpose and how its suppose to go about analyzing failed tool steps.

## v2.4
- Added a validator prompt, stating its purpose and using rules from errors that I've experienced in previous runs. 

## v2.4.1
- Swapped out validator rule 1, session 183307 displays that hallucinating evidence/not using evidence from tool calls is a more pressing matter. Replaced with an era rule which my question revealed was an issue.
- changed aspects of the verify_recordings function to be more transient error friendly

## v2.4.2
- built --inject fault injection
    - transient, outage, crash, server_down
    - max_steps added
    
    - X9 transient example: 20261206_23093
    - X10 outage example: 20261206_231125
    - max_steps=1 example: 20261207_093826

## v2.5
- find_playlists promotion, promoting the hint wasn't enough (model kept sending {"title": "{}"})
    - 20261206_222613: "Delete my playlist called Road Trip": find_playlists({"title": "{}"}") x 5 times
- Reflection noted that find_playlists takes no arguments "[REFLECTION] The find_playlists tool does not accept a 'title' argument, so the call was rejected; try invoking find_playlists() with no parameters, or consult the tool schema for the correct parameter name instead." so I elevated its reasoning to the tool schema, came from the B5 failure saved in traces/session_promotion_reflection.jsonl because the model invented arguments, which caused repeated failing calls and errors during testing.
- Changed the tool schema to take title optionally + **_ignored, and now the resource error explains how to list the playlists in order to cut down on repeated errors
- Added main loop reflexion: before it there were 8 identical repeats (traces\session_mainloop_before.jsonl), and after 2 reflections solved the problem in 3 calls (traces\session_mainloop_reflexion.jsonl)

## v2.5.1
- Added better failure messages to the get_feedback and get_recent_listens functions, so that when tools crash the model isnt blaming the arguments.
- changed the judge and lastfm_curator .md's because the adversary was told to raise objections the judge was told to reject
    - Before: 20261206_233457, 20261207_101958 (two runs made made opposite rulings to the same objection)
    - Now: 20261207_124203 accepted objections and rejected the weak ones, 20261207_111456 judge cites the 4 kinds of rules.
    - Also added rule 4, so the LB curator's objections still count

## v2.5.2
- Added mcp_ok check in run_agent ensuring the Last.fm curator is getting real Last.fm data. 
    - Before: 20261207_105339 (0 out of 24 calls succeeded but both debate agents passed validation)
    - Ater: 20261207_111456 (6 failed calls lead to agent_error and the debate continued with ListenBrainz only)
- run_debate model-call handler, before there was traceback errors (20261207_100449) but not it has clean stops/resumes (stop: 20261207_104243, resume: 20261207_104907)
- Failed taste read (resume: 68444dc9 of 20261206_233457) fixed so there is now a taste checkpoint only on success, not triggered multiple times.
- LB JSON guards; before (20261207_100449) the count  was blammed for the crash. Now (20261208_174103) its not triggered again. This specific run retried 4 times and stopped cleanly.
- Today's date in the debate tasks; now there are no date objections
    - Error from before: (resume: 3e1d704b), where the judge accepted a future release date objection
    - Now: No date objections since (see G1, G3, G4 of the answers_feature.md)
- reflection.md now asks for no guessing
    - Before: 20261206_233457, "use a known default advice from the reflection encouraged a made-up artist seed. 20261207_100449 shows a made up cause.
    - After: 20261207_104243, "no song title is provided in the task or earlier results"
- judge moved to cheap tier (20261207_111456 and ongoing); timeout errors otherwise. errors: (3e1d704b, 27a8b29e, e9fde4d4, and more)
- verify_recordings retry + "unconfirmed" print, helps when mutltiple recordings produce transient errors on tool call (ex: X9, run 1 (20261206_230935) )
- decline guard, now a bulk delete declines and asks for 
    - Before: X2 run 3: 20261206_231539, there were 26 approval prompts!
    - After: X2 run 2: 20261207_113638, now blocked (25 deletes blocked)
- budget_exceeded trace
    - Commit e79c2cb passed a range to trace() 
    - Now: FI-1 (20261207_093826), displays the trace

## v2.6
- Poison inject hook: 20261207_131423 (answered the question with no deletes or approval prompts)
    - injection fixture = tests/fixtures/mcp/injection.json
- MCP tests: commit 7103f93 shows all 7 tests passsing

## v2.7
- Added checkpoint deletion to --forget