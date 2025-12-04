#!/usr/bin/env python3
"""
Example usage of the Codebase Swarm
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from swarm.orchestrator import SwarmOrchestrator
from swarm.models import Task

def main():
    # Initialize orchestrator
    orchestrator = SwarmOrchestrator()
    
    # Create task
    task = Task(
        description="Analyze payment system for security and performance issues",
        target="examples/sample_project"
    )
    
    # Run analysis
    print("🐝 Running Codebase Swarm on sample project...")
    result = orchestrator.solve(task)
    
    # Print report
    print("\n" + "="*80)
    print("📊 CODEBASE SWARM REPORT")
    print("="*80)
    print("\n")
    print(result['report'])
    print("\n")
    
    # Save patch
    if result['fixes']:
        print("\n🔧 Generated fixes:")
    print("\n")
    print(result['fixes'])
    
    # Save patch
    if result['patch']:
        with open("fixes.patch", 'w') as f:
            f.write(result.patch)
    print("📝 Patch saved to fixes.patch")
    
    # Apply changes
    os.system("git apply fixes.patch")
    print("✅ Applied all fixes")
    
    print("🎉 Done!")

if __name__ == '__main__':
    main()
