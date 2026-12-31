import os
from langchain_openrouter import ChatOpenRouter

llm = ChatOpenRouter(model=os.getenv("OPENROUTER_MODEL"), temperature=0)
response = llm.invoke("Write me a haiku about Portland State University")
print(response.text)
