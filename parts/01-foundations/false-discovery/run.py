"""Run the standalone Part I pilot from its original course path."""

from pathlib import Path
from runpy import run_path

if __name__ == "__main__":
    course_root = Path(__file__).resolve().parents[3]
    run_path(str(course_root / "docs" / "labs" / "false_discovery.py"), run_name="__main__")
