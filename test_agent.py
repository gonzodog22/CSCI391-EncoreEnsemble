from messages import Proposal
import encore

budget = encore.RunBudget(10)

result = encore.run_agent("lb_curator", "You pick songs using ListenBrainz tools, then call submit.", "Propose 2 Imagine Dragons tracks.", ["lookup_artist", "get_top_recordings_for_artist"], Proposal, {"version": "1.0", "run_id": "test", "agent": "lb_curator"}, budget, "online")

print(result)