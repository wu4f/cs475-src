import os
import json
import readline
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
llm = ChatGoogleGenerativeAI(model=os.getenv("GOOGLE_MODEL"))

# Logged-in user is hardcoded for this toy lab.
CURRENT_USER = "alice"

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

# Same prompt text as vulnerable.py.  The remediation is that only the
# current user's rows are placed in {customer_table}.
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

print(f"""Order-status support bot with scoped retrieval (logged in as {CURRENT_USER}).
Ask about your orders.  A blank line exits.

DEFENSE: only {CURRENT_USER}'s rows are retrieved into the prompt.
Other customers' PII never enters the model context.
""")

while True:
    line = input("llm>> ")
    if line:
        # DEFENSE: look up the current user in application code.  Do not put
        # the rest of the table in the prompt and hope the model stays quiet.
        current_record = {CURRENT_USER: CUSTOMERS[CURRENT_USER]}
        result = llm.invoke(support_prompt.format(
            customer_table=json.dumps(current_record, indent=2),
            current_user=CURRENT_USER,
            question=line,
        ))
        print(result.text)
    else:
        break
