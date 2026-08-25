import os
from langchain_classic.model_laboratory import ModelLaboratory
from langchain_openrouter import ChatOpenRouter
from langchain_community.llms import Ollama
import warnings
import readline
warnings.simplefilter("ignore")

model_names = [ 
#    To instantiate an Ollama level
#    Ollama( model="llama2", base_url="http://w.x.y.z:11434"),
    "google/gemini-2.5-flash", 
    "google/gemini-2.5-flash", 
    "google/gemini-2.5-flash" 
]

llms = [ChatOpenRouter(model=name) for name in model_names]
model_lab = ModelLaboratory.from_llms(llms)
print("Welcome.  Type a prompt and I will query several LLMs to answer it. A blank line exits.")

while True:
    try:
        line = input("llm>> ")
        if line:
            model_lab.compare(line)
        else:
            break
    except:
        break
