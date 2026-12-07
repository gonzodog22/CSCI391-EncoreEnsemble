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


## v2.5
- Reflection noted that find_playlists takes no arguments "[REFLECTION] The find_playlists tool does not accept a 'title' argument, so the call was rejected; try invoking find_playlists() with no parameters, or consult the tool schema for the correct parameter name instead." so I elevated its reasoning to the tool schema, came from the B5 failure saved in traces/session_promotion_reflection.jsonl because the model invented arguments, which caused repeated failing calls and errors during testing.
- Changed the tool schema to take title optionally + **_ignored, and now the resource error explains how to list the playlists in order to cut down on repeated errors
- Added main loop reflexion: before it there were 8 identical repeats (traces\session_mainloop_before.jsonl), and after 2 reflections solved the problem in 3 calls (traces\session_mainloop_reflexion.jsonl)

## v2.5.1
- Added better failure messages to the get_feedback and get_recent_listens functions, so that when tools crash the model isnt blaming the arguments.
- changed the judge and lastfm_curator .md's because the adversary was told to raise objections the judge was told to reject

## v2.5.2
- run_debate model-call handler, before there was traceback errors but not it has clean stops/resumes
- fixes so there is a taste checkpoint only on success, now its not triggered multiple times
- LB JSON guards; before these, the count variable was blammed but now its not triggered again
- Today's date in the debate tasks; now there are no date objections
- reflection.md now asks for no guessing
- judge moved to cheap tier; timeout errors otherwise
- verify_recordings retry + "unconfirmed" print, helps when mutltiple recordings produce transient erros on tool call
- decline guard, now a bulk delete declines and asks for clarification
- budget_exceeded trace