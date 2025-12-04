"""Codebase Swarm CLI."""

import click
from swarm.orchestrator import SwarmOrchestrator
from swarm.models import Task
from swarm.tools.github_scanner import GitHubScanner
from swarm.config import config
import os

@click.group()
@click.version_option()
def cli():
    """Codebase Swarm - Multi-Agent Code Analysis System"""
    pass

@cli.command()
@click.argument('target', type=click.Path(exists=True))
@click.option('--task', default="Analyze codebase", help='Task description')
@click.option('--output', '-o', type=click.Path(), help='Output report file')
@click.option('--apply-fixes', is_flag=True, help='Apply generated fixes')
@click.option('--verbose', '-v', is_flag=True, help='Verbose output')
def local(target, task, output, apply_fixes, verbose):
    """Analyze local codebase"""
    _run_analysis(target, task, output, apply_fixes, verbose)

@cli.command()
@click.argument('repo_url')
@click.option('--branch', default='main', help='Git branch to analyze')
@click.option('--task', default="Analyze codebase", help='Task description')
@click.option('--output', '-o', type=click.Path(), help='Output report file')
@click.option('--apply-fixes', is_flag=True, help='Apply generated fixes')
@click.option('--verbose', '-v', is_flag=True, help='Verbose output')
def github(repo_url, branch, task, output, apply_fixes, verbose):
    """Analyze GitHub repository"""
    
    click.echo(click.style(f"Cloning repository: {repo_url}...", fg="cyan"))
    
    scanner = GitHubScanner(config.github_token, config.github_username)
    result = scanner.scan_repo(repo_url, branch)
    
    if not result["success"]:
        click.echo(click.style(f"ERROR: {result['error']}", fg="red"))
        return 1
    
    click.echo(click.style(f"Repository cloned successfully", fg="green"))
    click.echo(f"Path: {result['local_path']}")
    click.echo(f"Files: {len(result['files'])} Python files found")
    click.echo(f"Analysis: {result['analysis']}")
    
    # Run analysis on cloned repository
    local_path = result['local_path']
    try:
        _run_analysis(local_path, task, output, apply_fixes, verbose)
    finally:
        scanner.cleanup()

@cli.command('config')
def config_cmd():
    """Show current configuration"""
    is_valid, errors = config.validate()
    
    click.echo("\n=== Codebase Swarm Configuration ===\n")
    click.echo(f"OpenAI Model: {config.model}")
    click.echo(f"Temperature: {config.temperature}")
    click.echo(f"Max Tokens: {config.max_tokens}")
    click.echo(f"Timeout: {config.timeout}s")
    click.echo(f"GitHub Configured: {config.has_github_config()}")
    click.echo(f"API Key Set: {'Yes' if config.openai_api_key else 'No'}")
    
    if not is_valid:
        click.echo(click.style("\nConfiguration Issues:", fg="yellow"))
        for error in errors:
            click.echo(f"  - {error}")
    else:
        click.echo(click.style("\nConfiguration is valid!", fg="green"))
    
    click.echo("\n=== Environment Variables ===")
    click.echo("OPENAI_API_KEY - Your OpenAI API key")
    click.echo("OPENAI_MODEL - Model to use (default: gpt-4-turbo)")
    click.echo("OPENAI_TEMPERATURE - Temperature 0-2 (default: 0.7)")
    click.echo("OPENAI_MAX_TOKENS - Max tokens 1-4096 (default: 2000)")
    click.echo("GITHUB_TOKEN - GitHub personal access token")
    click.echo("GITHUB_USERNAME - Your GitHub username")

@cli.command()
def init():
    """Initialize Swarm configuration"""
    click.echo(click.style("Setting up Codebase Swarm", fg="cyan", bold=True))
    click.echo("\nThis will create a .env file with your configuration.\n")
    
    api_key = click.prompt("Enter your OpenAI API key", hide_input=True)
    model = click.prompt("Enter OpenAI model", default="gpt-4-turbo", 
                        type=click.Choice(["gpt-4-turbo", "gpt-4", "gpt-3.5-turbo"]))
    
    github_enabled = click.confirm("Do you want to enable GitHub repository scanning?")
    github_token = ""
    github_username = ""
    
    if github_enabled:
        github_token = click.prompt("Enter your GitHub personal access token", hide_input=True)
        github_username = click.prompt("Enter your GitHub username")
    
    # Create .env file
    env_content = f"""# Codebase Swarm Configuration
OPENAI_API_KEY={api_key}
OPENAI_MODEL={model}
OPENAI_TEMPERATURE=0.7
OPENAI_MAX_TOKENS=2000
REQUEST_TIMEOUT=30
"""
    
    if github_enabled:
        env_content += f"""GITHUB_TOKEN={github_token}
GITHUB_USERNAME={github_username}
"""
    
    with open('.env', 'w') as f:
        f.write(env_content)
    
    click.echo(click.style("Configuration saved to .env", fg="green"))
    click.echo("Run 'swarm config' to verify your setup")

def _run_analysis(target, task, output, apply_fixes, verbose):
    """Internal function to run analysis"""
    click.echo(click.style("Starting Codebase Swarm...", fg="cyan", bold=True))
    
    # Validate config
    is_valid, errors = config.validate()
    if not is_valid:
        click.echo(click.style("Configuration Error:", fg="red"))
        for error in errors:
            click.echo(f"  - {error}")
        click.echo("\nRun 'swarm config' to see configuration guide")
        return 1
    
    # Initialize orchestrator
    orchestrator = SwarmOrchestrator()
    
    # Create task
    task_obj = Task(description=task, target=target)
    
    # Run analysis
    try:
        result = orchestrator.solve(task_obj)
        
        # Display summary
        click.echo("\n" + click.style("Analysis Complete!", fg="green", bold=True))
        click.echo(f"Architecture: {len(result['architecture'].get('functions', []))} functions analyzed")
        click.echo(f"Security: {len(result['security'].get('vulnerabilities', []))} vulnerabilities found")
        click.echo(f"Performance: {len(result['performance'].get('bottlenecks', []))} bottlenecks detected")
        click.echo(f"Testing: {result['testing'].get('coverage', {}).get('coverage_percentage', 0)}% coverage")
        click.echo(f"Fixes: {len(result['fixes'].get('fixes', []))} fixes generated")
        
        # Save report
        if output:
            try:
                with open(output, 'w', encoding='utf-8') as f:
                    f.write(result['report'])
                click.echo(f"\nReport saved to: {click.style(output, fg='blue')}")
            except (UnicodeEncodeError, OSError) as e:
                click.echo(f"Warning: Could not write report with full formatting: {e}", err=True)
        
        # Save patch
        patch_file = "fixes.patch"
        if result['fixes'].get('patch'):
            try:
                with open(patch_file, 'w', encoding='utf-8') as f:
                    f.write(result['fixes']['patch'])
                click.echo(f"Patch saved to: {click.style(patch_file, fg='blue')}")
            except (UnicodeEncodeError, OSError) as e:
                click.echo(f"Warning: Could not write patch file: {e}", err=True)
            
            if apply_fixes:
                os.system(f"git apply {patch_file}")
                click.echo(click.style("Fixes applied successfully!", fg="green"))
            else:
                click.echo("Run with --apply-fixes to apply the patch")
        
        # Show critical issues
        critical_vulns = [v for v in result['security'].get('vulnerabilities', []) if v['severity'] == 'critical']
        if critical_vulns:
            click.echo("\n" + click.style("CRITICAL ISSUES FOUND:", fg="red", bold=True))
            for vuln in critical_vulns:
                click.echo(f"   - {vuln['type']} at line {vuln['line']}")
        
        return 0
    
    except Exception as e:
        click.echo(click.style(f"ERROR: {e}", fg="red"))
        if verbose:
            import traceback
            traceback.print_exc()
        return 1

def main():
    """Main entry point"""
    cli()

if __name__ == '__main__':
    main()
