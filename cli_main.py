import click
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from rich.tree import Tree
from rich import print as rprint
from pyfiglet import Figlet
from swarm.orchestrator import SwarmOrchestrator
from swarm.models import Task
import os
import sys

console = Console()

def print_banner():
    """Print epic ASCII banner"""
    figlet = Figlet(font='slant', width=120)
    banner = figlet.renderText('Codebase Swarm')
    console.print(f"[bold cyan]{banner}[/bold cyan]")
    console.print("[bold]Multi-Agent Code Analysis System[/bold]\n", justify="center")
    console.print("[dim]Agents: Security, Performance, Testing, Architecture, Refactorer[/dim]\n", justify="center")

def print_file_tree(path, tree=None):
    """Print beautiful file tree"""
    if tree is None:
        tree = Tree(os.path.basename(path))
    
    try:
        for entry in os.scandir(path):
            if entry.is_file() and entry.name.endswith('.py'):
                tree.add(entry.name)
            elif entry.is_dir() and not entry.name.startswith('.'):
                branch = tree.add(entry.name)
                print_file_tree(entry.path, branch)
    except PermissionError:
        pass
    
    return tree

def interactive_menu():
    """Interactive menu with arrow keys"""
    console.print(Panel.fit(
        "[bold cyan]Select Analysis Mode:[/bold cyan]\n\n"
        "  [bold white]1[/bold white] Security Analysis\n"
        "  [bold white]2[/bold white] Performance Analysis\n"
        "  [bold white]3[/bold white] Test Coverage Analysis\n"
        "  [bold white]4[/bold white] Architecture Analysis\n"
        "  [bold white]5[/bold white] All-in-One Analysis\n"
        "  [bold white]6[/bold white] Generate Report\n"
        "  [bold white]7[/bold white] Custom Rules\n"
        "  [bold white]8[/bold white] Exit\n\n"
        "[dim]Use arrow keys or type number[/dim]",
        title="[bold]Main Menu[/bold]",
        border_style="cyan",
        padding=(1, 2)
    ))
    
    choice = console.input("\n[bold cyan]-> Enter choice: [/bold cyan]")
    return choice.strip()

def display_security_table(security_result):
    """Display security vulnerabilities in a rich table"""
    vulns = security_result.get('vulnerabilities', [])
    
    if not vulns:
        console.print("[bold green]No vulnerabilities found![/bold green]")
        return
    
    table = Table(title="Security Vulnerabilities", border_style="red")
    table.add_column("Type", style="red", no_wrap=True)
    table.add_column("Severity", style="yellow")
    table.add_column("File:Line", style="white")
    table.add_column("Code", style="dim")
    
    for vuln in vulns[:10]:  # Show top 10
        table.add_row(
            vuln['type'][:30],
            vuln['severity'].upper(),
            f"{vuln.get('file', 'unknown')}:{vuln['line']}",
            vuln['code'][:40] + "..."
        )
    
    console.print(table)
    console.print(f"\n[dim]Showing 10 of {len(vulns)} vulnerabilities[/dim]")

def display_performance_table(performance_result):
    """Display performance bottlenecks"""
    bottlenecks = performance_result.get('bottlenecks', [])
    
    if not bottlenecks:
        console.print("[bold green]No bottlenecks found![/bold green]")
        return
    
    table = Table(title="Performance Bottlenecks", border_style="yellow")
    table.add_column("Type", style="yellow")
    table.add_column("Severity", style="red")
    table.add_column("Impact", style="white")
    table.add_column("Line", style="dim")
    
    for bottleneck in bottlenecks[:10]:
        table.add_row(
            bottleneck['type'][:25],
            bottleneck['severity'].upper(),
            bottleneck['impact'][:30],
            str(bottleneck['line'])
        )
    
    console.print(table)

def display_fixes_summary(fixes_result):
    """Display fixes in a beautiful format"""
    fixes = fixes_result.get('fixes', [])
    
    if not fixes:
        console.print("[bold green]No fixes needed![/bold green]")
        return
    
    console.print(f"[bold cyan]Generated {len(fixes)} fixes:[/bold cyan]\n")
    
    for i, fix in enumerate(fixes[:5], 1):
        console.print(Panel(
            f"[red]Before:[/red]\n"
            f"{fix.get('vulnerable_code', 'N/A')}\n\n"
            f"[green]After:[/green]\n"
            f"{fix.get('fixed_code', 'N/A')}\n\n"
            f"[cyan]Why:[/cyan] {fix.get('explanation', 'No explanation')}",
            title=f"Fix #{i}: {fix.get('issue', 'Unknown')}",
            border_style="cyan"
        ))

@click.command()
@click.argument('target', type=click.Path(exists=True), required=False)
@click.option('--mode', '-m', type=click.Choice(['interactive', 'auto']), default='interactive')
@click.option('--output', '-o', type=click.Path(), help='Save report to file')
@click.option('--apply-fixes', is_flag=True, help='Auto-apply fixes')
@click.option('--tree', is_flag=True, help='Show file tree')
def main(target, mode, output, apply_fixes, tree):
    """Codebase Swarm - AI-Powered Code Analysis"""
    
    print_banner()
    
    if mode == 'interactive':
        while True:
            choice = interactive_menu()
            
            if choice == '8':
                console.print("\n[bold cyan]Goodbye![/bold cyan]")
                sys.exit(0)
            
            if not target:
                target = console.input("\n[bold cyan]Enter target path: [/bold cyan]")
                if not target or not os.path.exists(target):
                    console.print("[red]Invalid path![/red]")
                    continue
            
            if tree:
                console.print("\n[bold]File Structure:[/bold]")
                file_tree = print_file_tree(target)
                console.print(file_tree)
            
            # Map choice to analysis type
            analysis_map = {
                '1': 'security',
                '2': 'performance', 
                '3': 'testing',
                '4': 'architecture',
                '5': 'all',
                '6': 'all',  # Generate Report = run all analysis
                '7': 'all'   # Custom Rules = run all analysis
            }
            
            if choice not in analysis_map:
                console.print("[red]Invalid choice![/red]")
                continue
            
            analysis_type = analysis_map[choice]
            
            # Run analysis with progress bar
            try:
                with Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    console=console,
                    transient=True
                ) as progress:
                    
                    task_progress = progress.add_task(
                        f"[cyan]Running {analysis_type} analysis...[/cyan]",
                        total=None
                    )
                    
                    orchestrator = SwarmOrchestrator()
                    task_obj = Task(description=f"{analysis_type} analysis", target=target)
                    result = orchestrator.solve(task_obj)
                    
                    progress.update(task_progress, description="[green]Analysis complete![/green]")
            except Exception as e:
                console.print(f"[red]Error during analysis: {e}[/red]")
                console.print("[dim]Please check your target path and try again[/dim]")
                continue
            
            # Display results
            console.print("\n" + "="*80)
            console.print(f"[bold cyan]{analysis_type.upper()} RESULTS[/bold cyan]")
            console.print("="*80 + "\n")
            
            if analysis_type in ['security', 'all']:
                display_security_table(result['security'])
            
            if analysis_type in ['performance', 'all']:
                display_performance_table(result['performance'])
            
            if analysis_type in ['testing', 'all']:
                coverage = result['testing'].get('coverage', {}).get('coverage_percentage', 0)
                console.print(f"[bold]Test Coverage: {coverage}%[/bold]")
            
            if analysis_type in ['architecture', 'all']:
                arch = result['architecture']
                console.print(f"[bold]Functions: {len(arch.get('functions', []))} | Classes: {len(arch.get('classes', []))}[/bold]")
            
            # Show fixes
            if result['fixes'].get('fixes'):
                display_fixes_summary(result['fixes'])
            
            # Save report
            if output or click.confirm("\n[bold cyan]Save report?[/bold cyan]"):
                report_file = output or f"swarm_{analysis_type}_report.md"
                try:
                    with open(report_file, 'w', encoding='utf-8', errors='replace') as f:
                        f.write(result['report'])
                    console.print(f"[bold green]Report saved to {report_file}[/bold green]")
                except (IOError, OSError) as e:
                    console.print(f"[red]Error saving report: {e}[/red]")
            
            # Apply fixes
            if apply_fixes or click.confirm("\n[bold cyan]Apply fixes?[/bold cyan]"):
                if result['fixes'].get('patch'):
                    try:
                        with open('fixes.patch', 'w', encoding='utf-8', errors='replace') as f:
                            f.write(result['fixes']['patch'])
                        ret = os.system("git apply fixes.patch")
                        if ret == 0:
                            console.print("[bold green]Fixes applied successfully![/bold green]")
                        else:
                            console.print("[yellow]Git apply returned non-zero status. Check manually.[/yellow]")
                    except (IOError, OSError) as e:
                        console.print(f"[red]Error applying fixes: {e}[/red]")
                else:
                    console.print("[yellow]No fixes available to apply[/yellow]")
            
            # Continue?
            if not click.confirm("\n[bold cyan]Run another analysis?[/bold cyan]"):
                break
    
    else:  # Auto mode
        if not target:
            console.print("[red]Error: Target path required in auto mode[/red]")
            sys.exit(1)
        
        orchestrator = SwarmOrchestrator()
        task = Task(description="Complete analysis", target=target)
        
        try:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console
            ) as progress:
                progress.add_task("[cyan]Analyzing...[/cyan]", total=None)
                result = orchestrator.solve(task)
        except Exception as e:
            console.print(f"[red]Error during analysis: {e}[/red]")
            sys.exit(1)
        
        display_security_table(result['security'])
        display_performance_table(result['performance'])
        
        if output:
            try:
                with open(output, 'w', encoding='utf-8', errors='replace') as f:
                    f.write(result['report'])
                console.print(f"[green]Report saved to {output}[/green]")
            except (IOError, OSError) as e:
                console.print(f"[red]Error saving report: {e}[/red]")

if __name__ == '__main__':
    main()
