# Sample authentication code with security issues
def authenticate(username, password):
    # Vulnerable to SQL injection
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    user = execute(query)
    
    if user:
        # XSS vulnerability
        return f"<div>Welcome, {username}!</div>"
    
    return "Login failed"

def execute(query):
    print(f"Executing: {query}")
    return {"id": 1, "username": "admin"}
