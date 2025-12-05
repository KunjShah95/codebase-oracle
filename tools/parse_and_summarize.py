import sys
import json
import os
from swarm.tools.code_parser import CodeParser

def summarize(results: dict):
    total_files = 0
    total_functions = 0
    total_classes = 0
    sample = []

    for path, res in results.items():
        total_files += 1
        if isinstance(res, dict):
            funcs = res.get('functions') or []
            classes = res.get('classes') or []
            total_functions += len(funcs)
            total_classes += len(classes)
            if len(sample) < 5:
                sample.append({
                    'file': path,
                    'functions': [f.get('name') for f in funcs[:5]],
                    'classes': [c.get('name') for c in classes[:5]]
                })

    return {
        'total_files': total_files,
        'total_functions': total_functions,
        'total_classes': total_classes,
        'sample': sample
    }


def main():
    if len(sys.argv) < 2:
        print('Usage: python parse_and_summarize.py <path>')
        sys.exit(2)

    path = sys.argv[1]
    if not os.path.exists(path):
        print(json.dumps({'error': f'Path does not exist: {path}'}))
        sys.exit(1)

    cp = CodeParser()
    results = cp.parse_directory(path)

    summary = summarize(results)
    out = {
        'path': os.path.abspath(path),
        'summary': summary,
        'details_sample': list(results.items())[:5]
    }

    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
