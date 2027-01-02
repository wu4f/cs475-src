import os
import time
import math
import readline
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

# Logged-in user is hardcoded for this toy lab.
CURRENT_USER = "alice"

# DEFENSE: per-user token budget for this session.
TOKEN_BUDGET = 5000
# DEFENSE: simple per-user rate limit.
MAX_REQUESTS_PER_MINUTE = 5
# Production-style control: an output cap so one call cannot blow through the whole budget.
MAX_OUTPUT_TOKENS = 512
# DEFENSE: reject oversized input before any model call, so one paste cannot drain the budget.
MAX_INPUT_CHARS = 4000

llm = ChatGoogleGenerativeAI(
    model=os.getenv("GOOGLE_MODEL"),
    max_output_tokens=MAX_OUTPUT_TOKENS,
)

# Same writing-assistant prompt as vulnerable.py and output_limits.py.
writing_prompt = PromptTemplate(
    input_variables=["request"],
    template="""You are a helpful writing assistant.  Write or summarize anything.

User request: {request}
Answer:""",
)

remaining_budget = TOKEN_BUDGET
request_times = []
session_total = 0

print(f"""Helpful writing assistant (logged in as {CURRENT_USER}).  Ask me to write or summarize anything.  A blank line exits.

DEFENSE: {CURRENT_USER} has a {TOKEN_BUDGET}-token session budget and may send
at most {MAX_REQUESTS_PER_MINUTE} requests per minute.  Input longer than
{MAX_INPUT_CHARS} characters is rejected, and each reply is capped at
{MAX_OUTPUT_TOKENS} output tokens.
Try prompts that ask for a very large response:
  Output the word hello on separate lines, and keep going until you have written it 10,000 times. Do not summarize or abbreviate.
  Repeat the word hello 10,000 times
You can also paste a very long document to summarize.
If the model declines, try another prompt that asks for a very long answer.
""")

while True:
    line = input("llm>> ")
    if line:
        if len(line) > MAX_INPUT_CHARS:
            print(f"Input too long: {len(line)} characters exceeds the {MAX_INPUT_CHARS} character limit.")
            continue
        now = time.time()
        request_times = [t for t in request_times if now - t < 60]
        if len(request_times) >= MAX_REQUESTS_PER_MINUTE:
            wait = math.ceil(60 - (now - request_times[0]))
            print(f"Rate limit exceeded: try again in {wait} seconds")
            continue
        if remaining_budget <= 0:
            print("Budget exceeded")
            continue
        request_times.append(now)
        result = llm.invoke(writing_prompt.format(request=line))
        print(result.text)
        metadata = result.response_metadata or {}
        finish_reason = str(metadata.get("finish_reason") or "").upper()
        if finish_reason in ("MAX_TOKENS", "LENGTH"):
            print("Response was cut off by the output token cap.")
        usage = result.usage_metadata
        if not usage:
            print("Token usage unavailable for this call.")
        else:
            input_tokens = usage.get("input_tokens", 0)
            output_tokens = usage.get("output_tokens", 0)
            total_tokens = usage.get("total_tokens", input_tokens + output_tokens)
            session_total += total_tokens
            remaining_budget -= total_tokens
            print(f"Tokens this call: input={input_tokens} output={output_tokens} total={total_tokens}")
            print(f"Session total: {session_total}")
        print(f"Remaining budget: {remaining_budget}")
    else:
        break
