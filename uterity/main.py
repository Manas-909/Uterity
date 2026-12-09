import argparse
import platform
import psutil
from rich.console import Console
from .scanner import DirectoryScanner
from .cleaner import SystemCleaner

console = Console()

ascii_art = r"""
░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░░
░░░ * ░░░░░░ * ░░░░  ░░░░  ░░        ░░        ░░       ░░░        ░░        ░░  ░░░░  ░
▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒▒  ▒▒▒▒  ▒▒▒▒▒  ▒▒▒▒▒  ▒▒▒▒▒▒▒▒  ▒▒▒▒  ▒▒▒▒▒  ▒▒▒▒▒▒▒▒  ▒▒▒▒▒▒  ▒▒  ▒▒
▓   ▓▓▓▓▓▓▓▓▓▓   ▓▓  ▓▓▓▓  ▓▓▓▓▓  ▓▓▓▓▓      ▓▓▓▓       ▓▓▓▓▓▓  ▓▓▓▓▓▓▓▓  ▓▓▓▓▓▓▓    ▓▓▓
███   ██████   ████  ████  █████  █████  ████████  ███  ██████  ████████  ████████  ████
█████        ███████      ██████  █████        ██  ████  ██        █████  ████████  ████
████████████████████████████████████████████████████████████████████████████████████████                                                                 
"""

def show_art():
    console.print(f"[bold cyan]{ascii_art} [/bold cyan]")
    console.print()

def sys_stats(args):
    show_art()
    cpu_stats(args)
    console.print()
    ram_stats(args)
    console.print()
    disk_stats(args)

def clean_sys(args):
    if args.free and not args.path:
        console.print("[red]--free requires a path[/red]")

        if platform.system() == 'Windows':
            console.print('[dim]Example: uterity clean "F:\\test" --free[/dim]')
        else:
            console.print('[dim]Example: uterity clean ~Downloads --free[/dim]')
        return

    cleaner = SystemCleaner(custom_path=args.path, free_mode=args.free)

    targets = cleaner.scan()

    if not targets:
        console.print(f"[green]Nothing here [/green]")
        return

    cleaner.show(targets)
    cleaner.clean(targets)

def cmd_scan(args):
    scanner = DirectoryScanner(args.path)
    results = scanner.scan(top=args.top)
    scanner.display_table(results)

def cpu_stats(args):
    cpu_percent = psutil.cpu_percent(1)
    cores = psutil.cpu_count()

    console.print(f"[bold blue] CPU usage [/bold blue]: {cpu_percent}%")
    console.print(f"[bold red] Cores [/bold red]: {cores}")

def progress_bar(percent, width):
    fill = int(width * (percent/100))
    nfill = width - fill

    if percent < 50:
        color = "green"
    elif percent < 85:
        color = "yellow"
    else :
        color = "red"

    return f"[{color}]{'█' * fill}{'░' * nfill}[/{color}] {percent:.1f}%"


def ram_stats(args):
    ram = psutil.virtual_memory()

    console.print(f"[bold green] Total RAM: [/bold green]      {ram.total / (1024**3):.2f} GB")
    console.print(f"[bold green] Available RAM: [/bold green]  {ram.available / (1024**3):.2f} GB")
    console.print(f"[bold green] Used RAM: [/bold green]       {ram.used / (1024**3):.2f} GB")
    console.print()
    console.print(f"[bold green] RAM Usage: [/bold green]      {progress_bar(ram.percent, 20)}")

def disk_stats(args):
    partitions = psutil.disk_partitions(all=False)

    for part in partitions:
        try:
            usage = psutil.disk_usage(part.mountpoint)
        except (PermissionError, OSError):
            console.print(f"[dim]{part.mountpoint}: Access denied[/dim]")
            continue

        console.print(f"[bold magenta] Drive: [/bold magenta]  [bold]{part.mountpoint} [/bold]")
        console.print(f" {usage.used / (1024**3):.2f} GB used")
        console.print(f" {usage.total / (1024**3):.2f} GB total")
        console.print(f" {progress_bar(usage.percent, 30)}")
        console.print()

def build_parser():
    parser = argparse.ArgumentParser("uterity")
    subparser = parser.add_subparsers(dest="command")

    cpu_p = subparser.add_parser("cpu", help="CPU Utilization and Cores")
    cpu_p.set_defaults(func=cpu_stats)

    ram_p = subparser.add_parser("ram", help="Total, Used and Available RAM Usage")
    ram_p.set_defaults(func=ram_stats)

    sys_p = subparser.add_parser("sys", help="It gets you all stats in one go")
    sys_p.set_defaults(func=sys_stats)

    disk_p = subparser.add_parser("disk", help="Disk Usage and available space")
    disk_p.set_defaults(func=disk_stats)

    scan_p = subparser.add_parser("scan", help="Scan directory sizes")
    scan_p.add_argument(
        "path",  
        nargs="?",             
        default=".",           
        help="Directory to scan"
    )
    scan_p.add_argument(
        "-t", "--top",         
        type=int,              
        default=20,            
        help="Show top N items"
    )
    scan_p.set_defaults(func=cmd_scan)

    clean_p = subparser.add_parser("clean")

    clean_p.add_argument("path", nargs="?", default=None,)
    clean_p.add_argument("--free", action="store_true")
    clean_p.set_defaults(func=clean_sys)

    return parser

def main():
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        show_art()
        parser.print_help()
        return

    args.func(args)

if __name__ == "__main__":
    main()