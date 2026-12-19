"""Add the src-layout package to sys.path for direct script execution."""
from pathlib import Path
import sys


def add_src_to_path() -> None:
    source = str(Path(__file__).resolve().parent / "src")
    if source not in sys.path:
        sys.path.insert(0, source)
