import os
import shutil
import stat
from pathlib import Path

from rich import box
from rich.console import Console
from rich.table import Table
from rich.prompt import Confirm
from rich.markup import escape

console = Console()

import platform

def temp_dir():
    system = platform.system()

    if system == "Windows":
        return [
            os.path.expandvars(r"%TEMP%"),
            os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Windows\INetCache"),
            os.path.expandvars(r"%WINDIR%\Temp"),
        ]
    elif system == "Linux":
        return [
            "/tmp",                              
            "/var/tmp",                          
            os.path.expanduser("~/.cache"),      
            os.path.expanduser("~/.local/share/Trash"),  
        ]

    else:
        return [
            "/tmp",
            "/var/tmp",
            os.path.expanduser("~/Library/Caches"),
            os.path.expanduser("~/.Trash"),
        ]

def force_remove(func, path, exc_info):
    os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
    func(path)

class SystemCleaner:
    def __init__(self, custom_path=None,free_mode=False):
        self.clean_size = 0
        self.clean_count = 0
        self.custom_path = custom_path
        self.free_mode = free_mode

    def scan(self):
        targets = []

        if self.free_mode and self.custom_path:
            p = Path(self.custom_path)

            if not p.exists():
                console.print(f"[red]Not found: {p}[/red]")
                return targets

            if not p.is_dir():
                console.print(f"[red]Not a folder: {p}[/red]")
                return targets

            for entry in os.scandir(p):
                item_path = Path(entry.path) 
                size = 0
                count = 0

                try:
                    if entry.is_file(follow_symlinks=False):
                        size = entry.stat(follow_symlinks=False).st_size
                        count = 1
                    elif entry.is_dir(follow_symlinks=False):
                        for root, dirs, files in os.walk(item_path):
                            for f in files:
                                try:
                                    size += os.path.getsize(
                                        os.path.join(root, f)
                                    )
                                    count += 1
                                except OSError:
                                    continue

                    if size > 0:
                        targets.append({
                            "path": item_path,
                            "size": size,
                            "file_count": count,
                            "type": "dir" if entry.is_dir() else "file",
                        })

                except OSError:
                    continue

        else:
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
                            try:
                                size += os.path.getsize(f_path)
                                count += 1
                            except OSError:
                                continue

                if size > 0:
                    targets.append({
                        "path": p,
                        "size": size,
                        "file_count": count,
                        "type": "dir" if p.is_dir() else "file",
                    })

        targets.sort(key=lambda x: x["size"], reverse=True)
        return targets

    def show(self, targets):
        table = Table(title="Cleanable items", box=box.ROUNDED, show_lines=True)
        table.add_column("#", width=4)
        table.add_column("Type", width=5)
        table.add_column("Location", style="white", min_width=30)
        table.add_column("Size", style="green", width=12)
        table.add_column("Files", width=8)

        total_size = 0
        for i, item in enumerate(targets, 1):
            total_size += item["size"]
            icon = "📁" if item.get("type") == "dir" else "📄" 
            table.add_row(str(i), icon, str(item["path"]), f"{(item['size'] / 1024**3):.2f} GB", str(item["file_count"]),)

        console.print(table)
        console.print()
        console.print(f"[bold yellow]Total: {(total_size / 1024**3):.2f} GB [/bold yellow]")

    
    def clean(self, targets):
        total = sum(t["size"] for t in targets)

        if not Confirm.ask(f"[red]Delete {total / (1024**3):.2f} GB?[/red]"):
            console.print("[dim]Cancelled[/dim]")
            return

        for item in targets:
            path = item["path"]

            try:
                if path.is_file():
                    os.chmod(path, stat.S_IWRITE)
                    path.unlink()
                elif path.is_dir():
                    shutil.rmtree(path, onexc=force_remove)

                self.clean_size += item["size"]
                self.clean_count += item["file_count"]
                console.print(f"[green]Deleted:[/green] {escape(str(path))}")

            except (PermissionError, OSError) as e:
                console.print(f"[red]Failed:[/red] {path} — {e}")

        console.print()
        console.print(f"[green]Freed: {(self.clean_size / 1024**3):.2f} GB "
                      f"{self.clean_count} files [/green]")