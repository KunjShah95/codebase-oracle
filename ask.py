from langchain.chat_models import ChatOpenAI
from langchain.schema import SystemMessage, HumanMessage
import chromadb
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize Chroma client and collection
client = chromadb.PersistentClient(path="./chroma_db")
embedding_fn = OpenAIEmbeddingFunction(api_key=os.getenv("OPENAI_API_KEY"), model_name="text-embedding-3-small")
collection = client.get_collection(name="codebase", embedding_function=embedding_fn)

llm = ChatOpenAI(api_key=os.getenv("OPENAI_API_KEY"), model="gpt-4-turbo")

def ask(question: str):
    # 1. Retrieve relevant code
    results = collection.query(
        query_texts=[question],
        n_results=5
    )
    
    # 2. Build context - iterate over all results, not just first
    context = "\n\n".join([
        f"// {meta['file']}:{meta['line']}\n{doc}" 
        for doc, meta in zip(results['documents'], results['metadatas'])
    ])
    
    # 3. Ask LLM
    messages = [
        SystemMessage(content="You are a code expert. Answer using ONLY the provided code. Cite file:line for every claim."),
        HumanMessage(content=f"Question: {question}\n\nRelevant Code:\n{context}")
    ]
    
    return llm(messages).content

# Test it
print(ask("How is authentication handled?"))

