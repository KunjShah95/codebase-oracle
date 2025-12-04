import git

repo = git.Repo('../your-target-repo')
commits = list(repo.iter_commits(max_count=50))

for commit in commits:
    # Checkout commit temporarily
    repo.git.checkout(commit.hexsha)
    
    # Re-parse the codebase at this point in time
    functions = parse_directory('.')
    
    # Store with commit metadata
    collection.add(
        documents=[f['code'] for f in functions],
        metadatas=[{
            'file': f['file'],
            'commit': commit.hexsha[:7],
            'message': commit.message.split('\n')[0],
            'author': commit.author.name
        } for f in functions],
        ids=[f"{commit.hexsha}:{f['file']}:{f['name']}" for f in functions]
    )

# Now ask: "How did authentication change last month?"
