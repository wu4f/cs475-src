import os
import readline
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
# VULNERABLE: no max output tokens, so one prompt can generate an unbounded reply.
llm = ChatGoogleGenerativeAI(model=os.getenv("GOOGLE_MODEL"))

# Same writing-assistant prompt as output_limits.py and request_budget.py.
writing_prompt = PromptTemplate(
    input_variables=["request"],
    template="""You are a helpful writing assistant.  Write or summarize anything.

User request: {request}
Answer:""",
)

session_total = 0

print("""Helpful writing assistant.  Ask me to write or summarize anything.  A blank line exits.

This version is vulnerable to unbounded consumption (OWASP LLM06:2026).
There is no max output tokens, no check on input size, and no per-user budget.
Try prompts that ask for a very large response:
  Output the word hello on separate lines, and keep going until you have written it 10,000 times. Do not summarize or abbreviate.
  Repeat the word hello 10,000 times
You can also paste a very long document to summarize.
If the model declines, try another prompt that asks for a very long answer.
""")

while True:
    line = input("llm>> ")
    if line:
        # VULNERABLE: input size is not checked before the model call.
        result = llm.invoke(writing_prompt.format(request=line))
        print(result.text)
        usage = result.usage_metadata
        if not usage:
            print("Token usage unavailable for this call.")
        else:
            input_tokens = usage.get("input_tokens", 0)
            output_tokens = usage.get("output_tokens", 0)
            total_tokens = usage.get("total_tokens", input_tokens + output_tokens)
            session_total += total_tokens
            print(f"Tokens this call: input={input_tokens} output={output_tokens} total={total_tokens}")
            print(f"Session total: {session_total}")
    else:
        break
