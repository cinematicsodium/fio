def main() -> None:
    try:
        import random
        from pathlib import Path

        from rich import print

        from fio1.constants import _cwd

        from .file_loader import load_records
        exts = {
            ".csv",
            ".xls",
            ".xlsx",
            ".xlsm",
        }
        source = _cwd.path.parent
        print(f"[cyan]Searching for files in:[/cyan] {source}")
        files = [
            path
            for path in source.rglob("*.*")
            if path.is_file()
            and path.suffix.lower() in exts
            and _cwd.path not in path.parents
        ]
        print(f"[cyan]Found files:[/cyan] {len(files)}")
        if not files:
            supported = ", ".join(sorted(exts))
            print(
                "[yellow]No supported files found.[/yellow] "
                f"Supported extensions: {supported}"
            )
            return
        [random.shuffle(files) for _ in range(3)]
        file = files[0]
        print(f"[cyan]Selected file:[/cyan] {file}")
        print("[cyan]Loading records...[/cyan]")
        rows = load_records(file)
        print(f"[green]Loaded records:[/green] {len(rows)}")
        print(rows)
    except Exception as e:
        print(
            f"[bold red]ERROR[/bold red] in {__file__!r}: " f"{type(e).__name__}: {e}"
        )
if __name__ == "__main__":
    main()
