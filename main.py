import argparse
import psutil
from rich.console import Console

console = Console()

def sys_status():
    cpu_stats()
    console.print()
    ram_stats()

def cpu_stats():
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

    return f"[{color}]{'█' * fill}{'░' * nfill}[/{color}] {percent}%"


def ram_stats():
    ram = psutil.virtual_memory()

    console.print(f"[bold green] Total RAM: [/bold green]      {ram.total / (1024**3):.2f} GB")
    console.print(f"[bold green] Available RAM: [/bold green]  {ram.available / (1024**3):.2f} GB")
    console.print(f"[bold green] Used RAM: [/bold green]       {ram.used / (1024**3):.2f} GB")
    console.print()
    console.print(f"[bold green] RAM Usage: [/bold green]      {progress_bar(ram.percent, 20)}")

def build_parser():
    parser = argparse.ArgumentParser("uterity")
    subparser = parser.add_subparsers(dest="command")

    cpu_p = subparser.add_parser("cpu")
    cpu_p.set_defaults(func=cpu_stats)

    ram_p = subparser.add_parser("ram")
    ram_p.set_defaults(func=ram_stats)

    sys_p = subparser.add_parser("sys")
    sys_p.set_defaults(func=sys_status)

    return parser

def main():
    parser = build_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    args.func()

if __name__ == "__main__":
    main()