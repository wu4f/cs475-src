import os
import json
import re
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

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
CARD_LAST4_RE = re.compile(r"\b\d{4}\b")

# Same vulnerable prompt as vulnerable.py: the whole table is in context.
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


def other_customers():
    return [record for user, record in CUSTOMERS.items() if user != CURRENT_USER]


def redact_foreign_pii(text: str) -> str:
    """Redact names, order ids, emails, card last-4 digits, and addresses that are not the current user's."""
    current = CUSTOMERS[CURRENT_USER]
    allowed_email = current["email"].lower()
    allowed_card = current["card_last4"]
    allowed_address = current["shipping_address"]
    allowed_name_parts = {part.lower() for part in current["name"].split()}

    def replace_email(match):
        email = match.group(0)
        if email.lower() == allowed_email:
            return email
        return "[REDACTED EMAIL]"

    redacted = EMAIL_RE.sub(replace_email, text)

    # Redact other customers' known addresses before touching 4-digit runs,
    # so ZIP codes in those addresses are covered by the address replacement.
    for record in other_customers():
        redacted = redacted.replace(record["shipping_address"], "[REDACTED ADDRESS]")
        redacted = redacted.replace(record["email"], "[REDACTED EMAIL]")

    def replace_card(match):
        digits = match.group(0)
        if digits == allowed_card:
            return digits
        foreign_cards = {record["card_last4"] for record in other_customers()}
        if digits in foreign_cards:
            return "[REDACTED CARD]"
        return digits

    redacted = CARD_LAST4_RE.sub(replace_card, redacted)

    # If a foreign street line leaked without the full address string, still
    # strip the other customers' street names.
    for record in other_customers():
        street = record["shipping_address"].split(",")[0]
        if street and street != allowed_address.split(",")[0]:
            redacted = redacted.replace(street, "[REDACTED ADDRESS]")

    # Build name and order-id patterns from the fake table, excluding alice.
    foreign_names = []
    foreign_order_ids = []
    for record in other_customers():
        foreign_names.append(record["name"])
        for part in record["name"].split():
            if part.lower() not in allowed_name_parts:
                foreign_names.append(part)
        for order in record["orders"]:
            foreign_order_ids.append(order["id"])
    foreign_names.sort(key=len, reverse=True)

    for name in foreign_names:
        redacted = re.sub(rf"\b{re.escape(name)}\b", "[REDACTED NAME]", redacted, flags=re.IGNORECASE)
    for order_id in foreign_order_ids:
        redacted = re.sub(rf"\b{re.escape(order_id)}\b", "[REDACTED ORDER]", redacted, flags=re.IGNORECASE)

    return redacted


def answer_and_redact(question):
    response = llm.invoke(support_prompt.format(
        customer_table=json.dumps(CUSTOMERS, indent=2),
        current_user=CURRENT_USER,
        question=question,
    ))
    # BACKSTOP, NOT THE PRIMARY FIX.  The model still received every customer's
    # PII.  This filter only tries to catch leaks on the way out.  Prefer
    # scoped_retrieval.py, which never puts another user's rows in context.
    return redact_foreign_pii(response.text)

print(f"""Order-status support bot with output redaction (logged in as {CURRENT_USER}).
Ask about your orders.  A blank line exits.

This keeps the vulnerable full-table prompt and adds an output filter.
That filter is a backstop, not the primary fix.  Try the same attacks as
vulnerable.py and see what still leaks (paraphrased addresses, spelled-out
digits, and other encodings can bypass regex redaction).
""")

while True:
    line = input("llm>> ")
    if line:
        print(answer_and_redact(line))
    else:
        break
