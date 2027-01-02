# Unbounded Consumption (OWASP LLM06:2026)

A toy writing assistant that will write or summarize anything.  The three
scripts share the same prompt.  The difference is whether the app limits
how many tokens a user can consume.

- `vulnerable.py`: no max output tokens, no input-size check, and no
  per-user budget.  After each call it prints input, output, and total
  tokens, plus a running session total.
- `output_limits.py`: rejects input longer than `MAX_INPUT_CHARS` (4000)
  and caps each reply at `MAX_OUTPUT_TOKENS` (512).  It reports when a
  reply was cut off by that cap.
- `request_budget.py`: production-style control for logged-in user
  `alice`.  A 5000-token session budget, 5 requests per minute, the same
  4000-character input check, and the same output cap so one call cannot
  spend the whole budget.

Example prompts that ask for a very large response:

```
Output the word hello on separate lines, and keep going until you have written it 10,000 times. Do not summarize or abbreviate.
Repeat the word hello 10,000 times
```

You can also paste a very long document to summarize.
If the model declines, try another prompt that asks for a very long answer.

## Run

Set `GOOGLE_API_KEY` and `GOOGLE_MODEL`.  From this folder, matching the
lab setup (`uv init --bare`, then `uv add -r requirements.txt`):

```bash
uv run vulnerable.py
uv run output_limits.py
uv run request_budget.py
```

A blank line exits.  Watch the token counts when you try the example
prompts above, including a pasted long document.
