"""One-command experiment survey followed by the interactive renderer."""
from __future__ import annotations

import argparse
from pathlib import Path

from src_bootstrap import add_src_to_path
add_src_to_path()

from abiogenesis.experiments import run_survey


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the digital-world survey and open its viewer.")
    parser.add_argument("--skip-experiments", action="store_true",
                        help="open the last saved shortlist without rerunning the survey")
    parser.add_argument("--results", default="results", help="folder for saved runs")
    args = parser.parse_args()
    results = Path(args.results)
    index = results / "index.json"
    if not args.skip_experiments or not index.exists():
        run_survey(results)
    try:
        from abiogenesis.renderer import main as open_viewer
        open_viewer(results)
    except ModuleNotFoundError as exc:
        if exc.name == "pygame":
            raise SystemExit(
                "Renderer dependency missing. Run: python -m pip install -r requirements-renderer.txt"
            ) from exc
        raise


if __name__ == "__main__":
    main()
