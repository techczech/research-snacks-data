# Model council, round 2: converge, then design an everyday-equivalents calculator (10 Dec 2026)

FOR AGENTS. Same three members (carbon, astra, fable). Read all three round-1 answers in this folder (`round1-carbon.md`, `round1-astra.md`, `round1-fable.md`) and re-read PACKET-round1.md. Write only `round2-<your-name>.md` here. No commits, no other files, no other models.

## Part A: converge (≤ 600 words)

1. Where you now agree with the other two, say so in one line each.
2. Where you still disagree, state the disagreement, your number, and the one argument that should decide it.
3. Your final figures, each with a 90% interval, in one table: Wh per blended API dollar; Wh per dollar by token type (output, uncached input, cache write, cached read); Claude Opus 5.5 kWh per million output tokens (output only, and with typical agent context); Wh per average ChatGPT/Codex query; Wh per average Opus 5.5 agent call; the 93-call session in kWh.

## Part B: design a fun metric and a calculator (Dominik's request)

Research Snacks (researchsnacks.semanticmachines.fyi) is a small public site of quick evidence checks. Dominik wants a fun, everyday-equivalents metric and a calculator for AI electricity use: e.g. cups of coffee (or another snack, fitting the site's name), minutes of Netflix binge-watching, and other things people do without thinking (a kettle boil, a hot shower minute, a phone charge, a toaster slice, a mile in an electric car, an oven hour...).

Propose (≤ 700 words):
1. **The headline unit.** One memorable unit, with its energy in Wh and the primary source for that figure (give URL). Argue why it beats the alternatives. Keep it honest: say whether it counts only electricity at the device or also the data centre/network (e.g. Netflix per hour: say which estimate, IEA/Carbon Brief ~0.08 kWh vs older higher figures).
2. **A ladder of 6–10 everyday equivalents**, each with Wh, source URL, and the boundary it counts.
3. **The calculator.** Inputs (model picked from the 13-model list, or provider; and usage given as: number of chats, agent hours, or a token bill with cached/input/output split, or dollars spent); what it outputs (central figure plus 90% range, shown in the everyday units); the formula it uses, using your Part A numbers; and what it shows by default so a casual visitor gets a result with one click.
4. **Three example results** a visitor would see: one ChatGPT-style chat, one hour of a coding agent on Opus 5.5, a month of heavy agent use (say $200 bill).
