"""GitHub repository scanning module."""

import os
import tempfile
import shutil
from typing import Dict, List, Any, Optional
import subprocess
from pathlib import Path

class GitHubScanner:
    """Scans GitHub repositories for analysis."""
    
    def __init__(self, github_token: str = "", github_username: str = ""):
        self.github_token = github_token
        self.github_username = github_username
        self.clone_dir = None
    
    def scan_repo(self, repo_url: str, branch: str = "main") -> Dict[str, Any]:
        """Clone and scan a GitHub repository.
        
        Args:
            repo_url: GitHub repository URL (e.g., owner/repo or full URL)
            branch: Branch to clone (default: main)
        
        Returns:
            Dictionary with scan results and local path
        """
        try:
            # Normalize repo URL
            if not repo_url.startswith("http"):
                repo_url = f"https://github.com/{repo_url}.git"
            elif not repo_url.endswith(".git"):
                repo_url = repo_url + ".git"
            
            # Create temporary directory
            self.clone_dir = tempfile.mkdtemp(prefix="swarm_repo_")
            
            # Clone repository
            clone_url = self._add_auth_to_url(repo_url)
            result = subprocess.run(
                ["git", "clone", "--depth", "1", "--branch", branch, clone_url, self.clone_dir],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode != 0:
                return {
                    "success": False,
                    "error": result.stderr or "Failed to clone repository",
                    "repo_url": repo_url
                }
            
            # Analyze repository structure
            analysis = self._analyze_repo_structure()
            
            return {
                "success": True,
                "repo_url": repo_url,
                "local_path": self.clone_dir,
                "branch": branch,
                "analysis": analysis,
                "files": self._get_python_files()
            }
        
        except subprocess.TimeoutExpired:
            self.cleanup()
            return {
                "success": False,
                "error": "Repository clone timed out",
                "repo_url": repo_url
            }
        except Exception as e:
            self.cleanup()
            return {
                "success": False,
                "error": str(e),
                "repo_url": repo_url
            }
    
    def _add_auth_to_url(self, url: str) -> str:
        """Add GitHub token to URL for authentication."""
        if self.github_token and "https://" in url:
            return url.replace("https://", f"https://{self.github_username}:{self.github_token}@")
        return url
    
    def _analyze_repo_structure(self) -> Dict[str, Any]:
        """Analyze the repository structure."""
        if not self.clone_dir or not os.path.exists(self.clone_dir):
            return {}
        
        analysis = {
            "total_files": 0,
            "python_files": 0,
            "test_files": 0,
            "config_files": [],
            "has_tests": False,
            "has_ci": False,
            "has_docs": False,
            "languages": {}
        }
        
        for root, dirs, files in os.walk(self.clone_dir):
            # Skip hidden and common directories
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['__pycache__', 'venv', 'env', 'node_modules']]
            
            for file in files:
                analysis["total_files"] += 1
                
                # Count Python files
                if file.endswith('.py'):
                    analysis["python_files"] += 1
                    if 'test' in file.lower():
                        analysis["test_files"] += 1
                        analysis["has_tests"] = True
                
                # Check for CI/CD
                if file in ['pytest.ini', 'setup.py', 'requirements.txt', 'Pipfile']:
                    analysis["config_files"].append(file)
                if file in ['.travis.yml', '.github/workflows/', 'gitlab-ci.yml']:
                    analysis["has_ci"] = True
                
                # Check for documentation
                if file in ['README.md', 'CONTRIBUTING.md', 'docs']:
                    analysis["has_docs"] = True
                
                # Track file extensions
                ext = Path(file).suffix or 'no_extension'
                analysis["languages"][ext] = analysis["languages"].get(ext, 0) + 1
        
        return analysis
    
    def _get_python_files(self) -> List[str]:
        """Get list of Python files in the repository."""
        python_files = []
        
        if not self.clone_dir or not os.path.exists(self.clone_dir):
            return python_files
        
        for root, dirs, files in os.walk(self.clone_dir):
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['__pycache__', 'venv', 'env']]
            
            for file in files:
                if file.endswith('.py'):
                    full_path = os.path.join(root, file)
                    rel_path = os.path.relpath(full_path, self.clone_dir)
                    python_files.append(rel_path)
        
        return python_files[:20]  # Return first 20 files
    
    def get_repo_path(self) -> Optional[str]:
        """Get the local path to the cloned repository."""
        return self.clone_dir if self.clone_dir and os.path.exists(self.clone_dir) else None
    
    def cleanup(self):
        """Clean up temporary directory."""
        if self.clone_dir and os.path.exists(self.clone_dir):
            try:
                shutil.rmtree(self.clone_dir)
                self.clone_dir = None
            except Exception as e:
                print(f"Warning: Could not clean up {self.clone_dir}: {e}")
    
    def __del__(self):
        """Ensure cleanup on deletion."""
        self.cleanup()
