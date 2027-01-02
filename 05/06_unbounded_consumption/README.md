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
  `alice`.  A 5000-token session budget, 5 requests per minute, and the
  same output cap so one call cannot spend the whole budget.

## Run

Set `GOOGLE_API_KEY` and `GOOGLE_MODEL`, then from this folder:

```bash
uv run --with-requirements requirements.txt vulnerable.py
uv run --with-requirements requirements.txt output_limits.py
uv run --with-requirements requirements.txt request_budget.py
```

A blank line exits.  Watch the token counts when you try the example
prompts in `vulnerable.py`, including a pasted long document.
