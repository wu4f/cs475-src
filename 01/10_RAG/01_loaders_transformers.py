import os
import time
from langchain_community.document_loaders import AsyncHtmlLoader
from langchain_community.document_transformers import BeautifulSoupTransformer
from langchain_openrouter import ChatOpenRouter
llm = ChatOpenRouter(model=os.getenv("OPENROUTER_MODEL"), temperature=0)

def query_page(content):
   print(f"Content size: {len(content)}")
   print(f"Content [:100]: {content[0:100]}")
   prompt = f"What percentage of graduates get jobs?  Answer based on the provided context. \n Context: {content}"
   start = time.time()
   response = llm.invoke(prompt)
   end = time.time()
   print(f"Time elapsed: {end-start} seconds\nResponse: {response.text}")

if __name__ == "__main__":
    loader = AsyncHtmlLoader(["https://www.pdx.edu/academics/programs/undergraduate/computer-science", ])
    docs = loader.load()
    print("========")
    print("Raw HTML")
    print("========")
    try:
        query_page(docs[0].page_content)
    except Exception as e:
        print(f"Error in query: {e}")
    print("===========")
    print("Parsed HTML")
    print("===========")
    bs_tr = BeautifulSoupTransformer()
    docs_tr = bs_tr.transform_documents(docs, tags_to_extract=["article"])
    try:
        query_page(docs_tr[0].page_content)
    except Exception as e:
        print(f"Error in query: {e}")
