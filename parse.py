from tree_sitter import Language, Parser
import os,json

Language.build_library('build/my-languages.so', ['tree-sitter-python'])
PY_LANG= Language('build/my-languages.so', 'python')

def parse_file(filepath):
    parser= Parser()
    parser.set_language(PY_LANG)
    
    with open(filepath, 'r', encoding='utf-8') as f:
        tree = parser.parse(f.read().encode())
    
    functions = []
    cursor = tree.walk()
    
    def traverse(node, depth=0):
        if node.type == 'function_definition':
            # Grab function name and docstring
            func_name = node.child_by_field_name('name').text.decode()
            functions.append({
                'name': func_name,
                'file': filepath,
                'start': node.start_point[0]
            })
        for child in node.children:
            traverse(child, depth + 1)
            
    traverse(cursor.node)
    return functions

all_funcs = []
for root, _, files in os.walk("."):
    for f in files:
        if f.endswith('.py') and f != 'parse.py':
            try:
                all_funcs.extend(parse_file(os.path.join(root, f)))
            except Exception as e:
                print(f"Error parsing {f}: {e}")

print(f"Found {len(all_funcs)} functions")
print(json.dumps(all_funcs[:3], indent=2))

def build_call_graph(filepath):
    parser = Parser()
    parser.set_language(PY_LANG)
    
    with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
        tree = parser.parse(f.read().encode())
        
    calls = {}
    current_func = None
    
    def traverse(node):
        nonlocal current_func
        if node.type == 'function_definition':
            current_func = node.child_by_field_name('name').text.decode()
            calls[current_func] = []
        
        if node.type == 'call':
            func_called = node.child_by_field_name('function')
            if func_called and func_called.type == 'identifier':
                called_name = func_called.text.decode()
                if current_func:
                    calls[current_func].append(called_name)
        
        for child in node.children:
            traverse(child)
    
    traverse(tree.root_node)
    return calls

def  get_with_deps(func_name,graph):
    deps= graph.get(func_name,[])
    return [func_name] + deps
