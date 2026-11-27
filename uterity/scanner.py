import os
from pathlib import Path

from rich.table import Table
from rich import box
from rich.console import Console

console = Console()

class DirectoryScanner:
    def __init__(self, path: str = "."):
        self.path = Path(path).resolve()

        if not self.path.exists():
            raise FileNotFoundError(f"Path not found: {self.path}")
        if not self.path.is_dir():
            raise NotADirectoryError(f"Not a directory: {self.path}")

    def _dir_size(self, dir_path: Path) -> int:
        total = 0

        try:
            for entry in os.scandir(dir_path):
                try:
                    if entry.is_file(follow_symlinks=False):
                        total += entry.stat(follow_symlinks=False).st_size

                    elif entry.is_dir(follow_symlinks=False):
                        total += self._dir_size(Path(entry.path))

                except (PermissionError, OSError):
                    continue
        except (PermissionError, OSError):
            pass

        return total

    def scan(self, top: int = 20) -> list[dict]:
        results = []

        entries = list(os.scandir(self.path))

        for entry in entries:
            item_path = Path(entry.path)

            try:
                if entry.is_file(follow_symlinks=False):
                    size = entry.stat(follow_symlinks=False).st_size
                    results.append({
                        "name": entry.name,
                        "path": item_path,
                        "size": size,
                        "type": "file",
                    })

                elif entry.is_dir(follow_symlinks=False):
                    size = self._dir_size(item_path)
                    results.append({
                        "name": entry.name,
                        "path": item_path,
                        "size": size,
                        "type": "dir",
                    })
            except (PermissionError, OSError):
                continue

        results.sort(key=lambda x: x["size"], reverse=True)

        return results[:top]

    def display_table(self, results: list[dict]):
        table = Table(
            title=f"📁 Scan Results — {self.path}",
            box=box.ROUNDED,
            show_lines=True,
        )

        table.add_column("#", width=4)                   
        table.add_column("Type", width=5)        
        table.add_column("Name", style="bold white")
        table.add_column("Size", justify="right", style="green", width=12)
        table.add_column("Bar", width=35)

        max_size = max((r["size"] for r in results), default=1)

        for i, item in enumerate(results, 1):
            icon = "📁" if item["type"] == "dir" else "📄"

            pct = (item["size"] / max_size * 100) if max_size else 0

            filled = int(30 * pct / 100)
            empty = 30 - filled
            color = "green" if pct < 50 else "yellow" if pct < 75 else "red"
            bar = f"[{color}]{'█' * filled}{'░' * empty}[/{color}]"

            table.add_row(
                str(i),                          
                icon,
                item["name"],
                f"{(item["size"] / 1024**3):.2f} GB",
                bar,
            )

        console.print(table)