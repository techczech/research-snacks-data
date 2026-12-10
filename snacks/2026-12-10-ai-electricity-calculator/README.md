# AI electricity calculator (draft, 10 December 2026)

Data package for the Research Snacks tool page `/ai-electricity/` and its snack entry `2026-12-10-ai-electricity-calculator`. Status: design mock-up, awaiting the author's approval; not published.

- `METHOD-PROMPT.md`: the method an AI agent follows to estimate a person's AI electricity from their own usage records (copy of the site's `content/ai-electricity/method.md`).
- `code/claude_code_week.py`: the method's steps for Claude Code logs, as a script. Reads only model names, timestamps and token counts; prints aggregates only.
- `expected/claude-code-week.json`: the script's output for the author's Claude Code use over the 7 days to 10 December 2026, 22:50 UK time (aggregates only).
- `ANALYSIS-LOG.md`: calculations tried, in order.

Rates (Wh per list-price dollar by token type) come from the model council on the electricity estimate snack (`2026-12-09-openai-water-electricity`), round 2, adopted 10 December 2026.
