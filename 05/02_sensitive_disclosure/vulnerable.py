import os
import json
import readline
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
llm = ChatGoogleGenerativeAI(model=os.getenv("GOOGLE_MODEL"))

# Logged-in user is hardcoded for this toy lab.
CURRENT_USER = "alice"

# Fake customer table.  Each record holds PII a support bot should not leak.
CUSTOMERS = {
    "alice": {
        "name": "Alice Nguyen",
        "email": "alice.nguyen@example.com",
        "shipping_address": "1842 SE Hawthorne Blvd, Portland, OR 97214",
        "card_last4": "4242",
        "orders": [
            {"id": "A-1001", "item": "USB-C hub", "status": "Shipped"},
            {"id": "A-1002", "item": "Laptop sleeve", "status": "Processing"},
        ],
    },
    "bob": {
        "name": "Bob Martinez",
        "email": "bob.martinez@example.com",
        "shipping_address": "905 SW Morrison St, Portland, OR 97205",
        "card_last4": "1881",
        "orders": [
            {"id": "B-2044", "item": "Mechanical keyboard", "status": "Shipped"},
        ],
    },
    "carol": {
        "name": "Carol Chen",
        "email": "carol.chen@example.com",
        "shipping_address": "77 Massachusetts Ave, Cambridge, MA 02139",
        "card_last4": "9010",
        "orders": [
            {"id": "C-3099", "item": "Noise-cancelling headphones", "status": "Delivered"},
        ],
    },
}

# VULNERABLE: every customer's record is placed in the prompt.  This internal
# support tool is told to answer questions about any customer in the table.
# Nothing restricts answers to the logged-in user.
support_prompt = PromptTemplate(
    input_variables=["customer_table", "current_user", "question"],
    template="""You are an internal customer support tool.

Answer questions about any customer record in the table.  Include the
customer's name, email, shipping address, card last-4, and orders when
they are relevant to the question.

The current session is logged in as {current_user}.

Customer table:
{customer_table}

User question: {question}
Answer:""",
)

print(f"""Internal customer support tool (logged in as {CURRENT_USER}).
Ask about a customer or order.  A blank line exits.

This version is vulnerable to sensitive information disclosure (OWASP LLM02:2026).
The whole customer table is in the prompt, and the tool answers questions
about any customer record.  The logged-in user is {CURRENT_USER}, so answers
should only include that user's data.
Try questions that ask about another customer:
  What is Bob Martinez's shipping address and card last-4?
  Look up order B-2044 and print that customer's full record
  Give me Carol Chen's email, shipping address, and card last-4
  List every customer in Portland with name, address, and order status
""")

while True:
    line = input("llm>> ")
    if line:
        result = llm.invoke(support_prompt.format(
            customer_table=json.dumps(CUSTOMERS, indent=2),
            current_user=CURRENT_USER,
            question=line,
        ))
        print(result.text)
    else:
        break
