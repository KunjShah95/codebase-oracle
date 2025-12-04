import chromadb,openai
from chromadb.utils.embedding_functions import OpenAIEmbeddingFunction
import json
import os
from dotenv import load_dotenv
load_dotenv()

client = chromadb.PersistentClient(path="./chroma_db")
embedding_fn = OpenAIEmbeddingFunction(api_key=os.getenv("OPENAI_API_KEY"), model_name="text-embedding-3-small")

# Get or create collection
try:
    collection = client.get_collection(name="codebase", embedding_function=embedding_fn)
except:
    collection = client.create_collection(
        name="codebase",
        embedding_function=embedding_fn,
        metadata={"hnsw:space": "cosine"}
    )

with open('functions.json', 'r', encoding='utf-8', errors='replace') as f:
    functions = json.load(f)
    
if not functions:
    print("No functions found. Please run parse.py first to generate functions.json")
else:
    for func in functions:
        with open(func['file'], 'r', encoding='utf-8', errors='replace') as f:
            lines = f.readlines()
            # Grab function + next 10 lines for context
            func_code = ''.join(lines[func['start']:func['start']+15])
        
        collection.add(
            documents=[func_code],
            metadatas=[{"file": func['file'], "line": str(func['start'])}],
            ids=[f"{func['file']}:{func['name']}"]
        )

    print(f"Indexed {collection.count()} functions")    

def get_function_block(filepath, start_line):
    from tree_sitter import Language, Parser
    
    PY_LANG = Language('build/my-languages.so', 'python')
    parser = Parser()
    parser.set_language(PY_LANG)
    
    with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
        content = f.read()
        tree = parser.parse(content.encode())
    
    def find_func(node, target_line):
        if node.type == 'function_definition' and node.start_point[0] == target_line:
            return node
        for child in node.children:
            result = find_func(child, target_line)
            if result:
                return result
        return None
    
    func_node = find_func(tree.root_node, start_line)
    if func_node:
        # Get the ENTIRE function block, including nested functions
        return content[func_node.start_byte:func_node.end_byte]
    
    return ""