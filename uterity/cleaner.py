import os
import shutil
import stat
from pathlib import Path

from rich import box
from rich.console import Console
from rich.table import Table
from rich.prompt import Confirm

console = Console()

import platform

def temp_dir():
    system = platform.system()

    if system == "Windows":
        return [os.path.expandvars(r"%TEMP%")]
    else:
        return ["/tmp"]

def force_remove(func, path, exc_info):
    os.chmod(path, stat.S_IWRITE)
    func(path)

class SystemCleaner:
    def __init__(self, not_del, custom_path=None):
        self.not_del = not_del
        self.clean_size = 0
        self.clean_count = 0
        self.custom_path = custom_path

    def scan(self):
        targets = []

        if self.custom_path:
            paths = [self.custom_path]
        else:
            paths = temp_dir()

        for dirs in paths:
            p = Path(dirs)
            size = 0
            count = 0
            if not p.exists():
                continue

            if p.is_file():
                size = p.stat().st_size
                count = 1
            elif p.is_dir():
                for root, dirs, files in os.walk(p):
                    for f in files:
                        f_path = os.path.join(root, f)
                        size += os.path.getsize(f_path)
                        count += 1

            if size > 0:
                targets.append({"path": p, "size": size, "file_count": count,})

        targets.sort(key=lambda x: x["size"], reverse=True)
        return targets

    def show(self, targets):
        table = Table(title="Cleanable items", box=box.ROUNDED, show_lines=True)
        table.add_column("#", width=4)
        table.add_column("Location", style="white")
        table.add_column("Size", style="green", width=12)
        table.add_column("Files", width=8)

        total_size = 0
        for i, item in enumerate(targets, 1):
            total_size += item["size"]
            table.add_row(str(i), str(item["path"]), f"{(item['size'] / 1024**3):.2f} GB", str(item["file_count"]),)

        console.print(table)
        console.print()
        console.print(f"[bold yellow]Total: {(total_size / 1024**3):.2f} GB [/bold yellow]")

    
    def clean(self, targets):
        total = sum(t["size"] for t in targets)

        if self.not_del:
            console.print(f"[yellow]Cleaning would free {(total / 1024**3):.2f} GB [/yellow]")
        else:
            if not Confirm.ask(f"[red]Delete {(total / 1024**3):.2f} GB [/red]"):
                console.print("Cancelled")
                return

        for item in targets:
            path = item["path"]

            if self.not_del:
                console.print(f"[dim]would delete: [/dim] {path} {(item['size'] / 1024**3):.2f} GB")
                self.clean_size += item["size"]
                self.clean_count += item["file_count"]

            else:
                try:
                    if path.is_file():
                        os.chmod(path, stat.S_IWRITE)
                        path.unlink()
                    elif path.is_dir():
                        shutil.rmtree(path, onexc=force_remove)

                    self.clean_size += item["size"]
                    self.clean_count += item["file_count"]
                    console.print(f"[green]Deleted: [/green]{path}")

                except (PermissionError, OSError) as e:
                    console.print(f"[red]Failed:[/red] {path} — {e}")

                console.print()
                console.print(f"[green]Freed: {(self.clean_size / 1024**3):.2f} GB {self.clean_count} files [/green]")

