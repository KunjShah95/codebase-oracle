from langchain.schema import SystemMessage, HumanMessage
import chromadb
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
import os
from dotenv import load_dotenv
from swarm.llms.llm_provider import get_provider

load_dotenv()

# Initialize Chroma client and collection
client = chromadb.PersistentClient(path="./chroma_db")
embedding_fn = OpenAIEmbeddingFunction(api_key=os.getenv("OPENAI_API_KEY"), model_name="text-embedding-3-small")
collection = client.get_collection(name="codebase", embedding_function=embedding_fn)

# LLM provider (Ollama preferred if enabled)
_provider = get_provider()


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
        {"role": "system", "content": "You are a code expert. Answer using ONLY the provided code. Cite file:line for every claim."},
        {"role": "user", "content": f"Question: {question}\n\nRelevant Code:\n{context}"}
    ]

    resp = _provider.chat(messages, temperature=float(os.getenv('OPENAI_TEMPERATURE', '0.7')), max_tokens=int(os.getenv('OPENAI_MAX_TOKENS', '2000')))
    if resp.get('text'):
        return resp['text']
    if resp.get('raw') and isinstance(resp['raw'], dict):
        # try to extract text from raw structure
        raw = resp['raw']
        choices = raw.get('choices') or []
        if choices:
            first = choices[0]
            msg = first.get('message') or {}
            return msg.get('content') or first.get('text') or str(raw)
    return resp.get('error') or str(resp)

# Test it
print(ask("How is authentication handled?"))

