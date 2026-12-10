# Analysis log

1. **Log test, 7 days, 5-minute gap rule** (rule chosen before seeing results, from the method draft). Claude Code logs under the three local Claude config folders, files changed in the last 168 hours, assistant responses deduplicated on message id and request id, `<synthetic>` skipped. 31,959 calls, 753 session files (747 with calls), 136.1 agent hours, 67.6 wall-clock hours. 235 calls per agent hour, 473 per wall-clock hour. 96.9 kWh (30.8–294.4) at the council's Anthropic rates; 3.03 Wh per call; 712 Wh per agent hour. Kept.
2. **Gap sensitivity** (run after seeing step 1, to show how much the pause rule matters). Calls per agent hour: 2 min 342, 5 min 235, 10 min 166, 15 min 135. Wh per agent hour: 1,037, 712, 502, 409. Kept as a range; the 5-minute rule stays the stated default because it was in the method before the run.
3. **Cache writes priced by cache length**: 1-hour writes at 2× input, 5-minute at 1.25×, from the per-response split. The brief named only 1.25×; Anthropic's list price for 1-hour writes is 2×. Decided before the run.

Choices made after seeing results: only the decision to report the gap sensitivity (step 2). It does not change the headline.
