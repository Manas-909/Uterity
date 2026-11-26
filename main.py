import argparse
import psutil
from rich.console import Console

console = Console()

def cpu_stats():
    cpu_percent = psutil.cpu_percent()
    console.print(f"[bold blue] CPU usage [/bold blue]: {cpu_percent}%")

def build_parser():
    parser = argparse.ArgumentParser("uterity")
    subparser = parser.add_subparsers(dest="command")

    cpu_p = subparser.add_parser("cpu")
    cpu_p.set_defaults(func=cpu_stats)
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